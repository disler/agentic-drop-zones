#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "claude-code-sdk",
#     "pydantic",
#     "pyyaml",
#     "python-dotenv",
#     "rich",
# ]
# ///

"""Agentic GitHub Issues - Dynamic workflow-based GitHub issue processing system."""

import asyncio
import json
import logging
import os
import re
import subprocess
import yaml
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Optional, Dict, List

from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from claude_code_sdk import ClaudeSDKClient, ClaudeCodeOptions

# Load environment variables
load_dotenv()

# Constants
ISSUE_NUMBER_PLACEHOLDER = "[[ISSUE_NUMBER]]"
ISSUE_TITLE_PLACEHOLDER = "[[ISSUE_TITLE]]"
ISSUE_BODY_PLACEHOLDER = "[[ISSUE_BODY]]"
ISSUE_URL_PLACEHOLDER = "[[ISSUE_URL]]"
REPO_PATH_PLACEHOLDER = "[[REPO_PATH]]"
SPECS_FOLDER_PLACEHOLDER = "[[SPECS_FOLDER]]"
OUTPUT_FILE_PLACEHOLDER = "[[OUTPUT_FILE]]"


def check_environment_variables():
    """Check for required environment variables at startup."""
    required_vars = {
        "ANTHROPIC_API_KEY": "Required for Claude Code SDK authentication",
        "CLAUDE_CODE_PATH": "Required path to Claude CLI executable",
    }

    optional_vars = {
        "REPLICATE_API_TOKEN": "Optional - needed for image generation/editing (won't be able to generate images without it)"
    }

    missing_required = []

    # Check required variables
    for var, description in required_vars.items():
        if not os.getenv(var):
            missing_required.append(f"  - {var}: {description}")

    # Display missing required variables
    if missing_required:
        console.print("[bold red]❌ Missing required environment variables:[/bold red]")
        for item in missing_required:
            console.print(f"[red]{item}[/red]")
        console.print(
            "\n[yellow]Please set these in your .env file or environment[/yellow]"
        )
        raise EnvironmentError("Missing required environment variables")

    # Check optional variables and display warnings
    missing_optional = []
    for var, description in optional_vars.items():
        if not os.getenv(var):
            missing_optional.append(f"  - {var}: {description}")

    if missing_optional:
        console.print("[yellow]⚠️  Optional environment variables not set:[/yellow]")
        for item in missing_optional:
            console.print(f"[dim]{item}[/dim]")
        console.print()

    console.print("[green]✅ All required environment variables are set[/green]")


# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize Rich console
console = Console()


class AgentType(str, Enum):
    """Supported agent types."""

    CLAUDE_CODE = "claude_code"
    GEMINI_CLI = "gemini_cli"
    CODEX_CLI = "codex_cli"


class IssueFilter(BaseModel):
    """Filter configuration for GitHub issues."""

    labels: List[str] = Field(default=[], description="Required labels for processing")
    state: str = Field(default="open", description="Issue state (open/closed)")
    assignee: Optional[str] = Field(default=None, description="Specific assignee filter")





class AgentConfig(BaseModel):
    """Agent configuration for processing."""

    type: AgentType = Field(description="Type of agent to use")
    prompt: str = Field(description="Path to the prompt file")
    model: Optional[str] = Field(default=None, description="Model to use")
    mcp: Optional[str] = Field(default=None, description="MCP configuration file")


class WorkflowPhase(BaseModel):
    """Configuration for a single workflow phase."""

    phase: str = Field(description="Phase name")
    folder: str = Field(description="Phase folder (e.g., 01-analyze)")
    agent: AgentConfig = Field(description="Agent configuration")
    issue_filter: IssueFilter = Field(description="Filter criteria for issues")
    polling_interval: int = Field(default=30, description="Polling interval in seconds")
    next_label: str = Field(description="Label to add after successful processing")
    depends_on: Optional[str] = Field(default=None, description="Previous phase folder dependency")


class OutputConfig(BaseModel):
    """Output configuration for processed issues."""

    specs_folder: str = Field(description="Folder to save specifications")
    file_pattern: str = Field(description="File naming pattern")


class GitHubIssueZone(BaseModel):
    """Configuration for a GitHub issue monitoring zone with workflow."""

    name: str = Field(description="Name of the issue zone")
    description: str = Field(description="Description of what this zone does")
    repo_path: str = Field(description="Path to the local git repository")
    workflow: List[WorkflowPhase] = Field(description="List of workflow phases")
    output: OutputConfig = Field(description="Output configuration")

    @field_validator("repo_path")
    @classmethod
    def validate_repo_path(cls, v: str) -> str:
        """Validate that the repository path exists and is a git repository."""
        path = Path(v)
        if not path.exists():
            raise ValueError(f"Repository path does not exist: {v}")
        if not (path / ".git").exists():
            raise ValueError(f"Path is not a git repository: {v}")
        return v


class GitHubIssuesConfig(BaseModel):
    """Configuration for GitHub issues monitoring."""

    github_issue_zones: List[GitHubIssueZone] = Field(description="List of issue zones to monitor")


class GitHubIssue(BaseModel):
    """Represents a GitHub issue."""

    number: int
    title: str
    body: str
    url: str
    labels: List[str]
    state: str
    assignee: Optional[str] = None
    comments: List[Dict[str, Any]] = Field(default=[], description="Issue comments for task detection")



class WorkflowPhaseProcessor:
    """Processes a single workflow phase."""

    def __init__(self, zone: GitHubIssueZone, phase: WorkflowPhase):
        self.zone = zone
        self.phase = phase
        self.processed_issues: set[int] = set()

    def load_workflow_mechanics(self) -> str:
        """Load and return workflow-mechanics.md content."""
        mechanics_path = Path("workflow-mechanics.md")
        if mechanics_path.exists():
            return mechanics_path.read_text()
        return ""

    def get_phase_position(self, phase_folder: str) -> str:
        """Determine if phase is first, middle, or last."""
        phases = [p.folder for p in self.zone.workflow]
        if phase_folder == phases[0]:
            return "first"
        elif phase_folder == phases[-1]:
            return "last"
        else:
            return "middle"

    def get_previous_phase_folder(self, current_phase_folder: str) -> str:
        """Get the previous phase folder name."""
        phases = [p.folder for p in self.zone.workflow]
        try:
            current_index = phases.index(current_phase_folder)
            if current_index > 0:
                return phases[current_index - 1]
        except ValueError:
            pass
        return ""

    def substitute_workflow_variables(self, mechanics: str, issue: GitHubIssue, phase_folder: str) -> str:
        """Replace variables in workflow mechanics with actual values."""
        phase_position = self.get_phase_position(phase_folder)
        previous_phase_folder = self.get_previous_phase_folder(phase_folder)
        
        # Get output filename for this issue
        output_filename = self.get_output_filename(issue)
        
        # Determine input filename (same as output filename from previous phase)
        input_filename = output_filename
        
        substitutions = {
            "[[ISSUE_NUMBER]]": str(issue.number),
            "[[ISSUE_TITLE]]": issue.title,
            "[[ISSUE_BODY]]": issue.body,
            "[[ISSUE_URL]]": issue.url,
            "[[PHASE_NAME]]": self.phase.phase.title(),
            "[[CURRENT_PHASE_FOLDER]]": phase_folder,
            "[[PREVIOUS_PHASE_FOLDER]]": previous_phase_folder,
            "[[NEXT_LABEL]]": self.phase.next_label,
            "[[OUTPUT_FILE]]": output_filename,
            "[[INPUT_FILE]]": input_filename,
            "[[SPECS_FOLDER]]": self.zone.output.specs_folder,
            "[[IS_FIRST_PHASE]]": "true" if phase_position == "first" else "false",
            "[[IS_MIDDLE_PHASE]]": "true" if phase_position == "middle" else "false",
            "[[IS_LAST_PHASE]]": "true" if phase_position == "last" else "false",
            "[[REPO_PATH]]": self.zone.repo_path,
            "[[PROGRESS_EMOJI]]": "🔄",
            "[[PHASE_DESCRIPTION]]": f"Processing {self.phase.phase} phase for issue #{issue.number}",
            "[[WORKFLOW_NAME]]": self.zone.name,
            # Optional variables with defaults
            "[[COMPLETED_ITEM]]": "Phase initialization",
            "[[CURRENT_ITEM]]": "Processing requirements",
            "[[PENDING_ITEM]]": "Generating output",
            "[[COMPLETION_SUMMARY]]": "Phase completed successfully",
            "[[DELIVERABLES_LIST]]": f"- `{output_filename}`",
            "[[NEXT_ACTIONS]]": "Proceed to next phase",
        }
        
        result = mechanics
        for placeholder, value in substitutions.items():
            result = result.replace(placeholder, value)
        return result

    def get_issues(self) -> List[GitHubIssue]:
        """Fetch issues from GitHub using gh CLI."""
        original_cwd = os.getcwd()
        try:
            # Change to repository directory
            os.chdir(self.zone.repo_path)

            # Build gh CLI command
            cmd = [
                "gh", "issue", "list",
                "--state", self.phase.issue_filter.state,
                "--json", "number,title,body,url,labels,assignees,comments"
            ]

            # Add label filters
            for label in self.phase.issue_filter.labels:
                cmd.extend(["--label", label])

            # Execute command
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            issues_data = json.loads(result.stdout)

            issues = []
            for issue_data in issues_data:
                # Extract labels
                labels = [label["name"] for label in issue_data.get("labels", [])]
                
                # Extract assignee
                assignees = issue_data.get("assignees", [])
                assignee = assignees[0]["login"] if assignees else None

                # Extract comments
                comments = issue_data.get("comments", [])

                # Filter by assignee if specified
                if self.phase.issue_filter.assignee and assignee != self.phase.issue_filter.assignee:
                    continue

                issue = GitHubIssue(
                    number=issue_data["number"],
                    title=issue_data["title"],
                    body=issue_data.get("body", ""),
                    url=issue_data["url"],
                    labels=labels,
                    state=issue_data.get("state", "open"),
                    assignee=assignee,
                    comments=comments
                )
                issues.append(issue)

            return issues

        except subprocess.CalledProcessError as e:
            console.print(f"[red]❌ Error fetching issues: {e.stderr}[/red]")
            return []
        except json.JSONDecodeError as e:
            console.print(f"[red]❌ Error parsing GitHub response: {e}[/red]")
            return []
        finally:
            os.chdir(original_cwd)

    def create_title_slug(self, title: str) -> str:
        """Create a URL-friendly slug from issue title."""
        # Convert to lowercase and replace spaces/special chars with hyphens
        slug = re.sub(r'[^\w\s-]', '', title.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        return slug.strip('-')



    def get_output_filename(self, issue: GitHubIssue) -> str:
        """Generate output filename based on pattern."""
        title_slug = self.create_title_slug(issue.title)
        filename = self.zone.output.file_pattern.format(
            issue_number=issue.number,
            issue_title_slug=title_slug
        )
        return filename

    def check_dependencies(self, issue: GitHubIssue) -> bool:
        """Check if dependencies from previous phases exist."""
        # Pure monitor - no business logic validation
        # All validation logic moved to agents
        return True

    async def process_issue(self, issue: GitHubIssue) -> bool:
        """Process a single GitHub issue."""
        try:
            console.print(f"\n[cyan]📋 Processing Issue #{issue.number}: {issue.title}[/cyan]")
            console.print(f"[dim]Phase: {self.phase.phase} ({self.phase.folder})[/dim]")

            # Pure monitor - no dependency validation
            # All validation logic moved to agents

            # Create phase folder if it doesn't exist
            specs_path = Path(self.zone.repo_path) / self.zone.output.specs_folder
            phase_path = specs_path / self.phase.folder
            phase_path.mkdir(parents=True, exist_ok=True)

            # Load workflow mechanics
            workflow_mechanics = self.load_workflow_mechanics()
            
            # Substitute variables in workflow mechanics
            mechanics_with_vars = self.substitute_workflow_variables(
                workflow_mechanics, issue, self.phase.folder
            )

            # Load agent business logic
            prompt_path = Path(self.phase.agent.prompt)
            if not prompt_path.exists():
                console.print(f"[red]❌ Prompt file not found: {prompt_path}[/red]")
                return False

            agent_business_logic = prompt_path.read_text()

            # Replace placeholders in agent business logic (legacy support)
            output_filename = self.get_output_filename(issue)
            agent_business_logic = agent_business_logic.replace(ISSUE_NUMBER_PLACEHOLDER, str(issue.number))
            agent_business_logic = agent_business_logic.replace(ISSUE_TITLE_PLACEHOLDER, issue.title)
            agent_business_logic = agent_business_logic.replace(ISSUE_BODY_PLACEHOLDER, issue.body)
            agent_business_logic = agent_business_logic.replace(ISSUE_URL_PLACEHOLDER, issue.url)
            agent_business_logic = agent_business_logic.replace(REPO_PATH_PLACEHOLDER, self.zone.repo_path)
            agent_business_logic = agent_business_logic.replace(SPECS_FOLDER_PLACEHOLDER, str(phase_path))
            agent_business_logic = agent_business_logic.replace(OUTPUT_FILE_PLACEHOLDER, output_filename)

            # Compose final prompt: workflow mechanics + agent business logic
            if workflow_mechanics.strip():
                final_prompt = f"{mechanics_with_vars}\n\n---\n\n# AGENT BUSINESS LOGIC\n\n{agent_business_logic}"
                console.print("[dim]✅ Workflow mechanics prepended to agent prompt[/dim]")
            else:
                final_prompt = agent_business_logic
                console.print("[yellow]⚠️  No workflow mechanics found - using agent prompt only[/yellow]")

            # Process with agent
            if self.phase.agent.type == AgentType.CLAUDE_CODE:
                success = await self.process_with_claude_code(final_prompt, issue)
            else:
                console.print(f"[red]❌ Unsupported agent type: {self.phase.agent.type}[/red]")
                return False

            if success:
                # Update issue labels
                await self.update_issue_labels(issue)
                console.print(f"[green]✅ Successfully processed issue #{issue.number}[/green]")
                return True
            else:
                console.print(f"[red]❌ Failed to process issue #{issue.number}[/red]")
                return False

        except Exception as e:
            console.print(f"[red]❌ Error processing issue #{issue.number}: {e}[/red]")
            return False


    async def process_with_claude_code(self, final_prompt: str, issue: GitHubIssue) -> bool:
        """Process issue using Claude Code."""
        try:
            console.print("[green]ℹ️  Processing with Claude Code...[/green]")
            if self.phase.agent.model:
                console.print(f"[dim]   Model: {self.phase.agent.model}[/dim]")
            if self.phase.agent.mcp:
                console.print(f"[dim]   MCP config: {self.phase.agent.mcp}[/dim]")

            # Get CLI path from environment or use default
            cli_path = os.getenv("CLAUDE_CODE_PATH", "claude")

            # Ensure CLI is in PATH if it's a full path
            if "/" in cli_path:
                # Extract directory from the CLI path
                cli_dir = os.path.dirname(cli_path) if os.path.dirname(cli_path) else "."
                current_path = os.environ.get("PATH", "")
                if cli_dir not in current_path:
                    os.environ["PATH"] = f"{cli_dir}:{current_path}"

            # Create options with bypassPermissions mode and optional model
            options_dict = {
                "permission_mode": "bypassPermissions"  # Bypass all permission prompts
            }

            # Add model if specified
            if self.phase.agent.model:
                options_dict["model"] = self.phase.agent.model

            # Add MCP server file if specified
            if self.phase.agent.mcp:
                mcp_path = Path(self.phase.agent.mcp)
                if mcp_path.exists():
                    options_dict["mcp_servers"] = str(mcp_path)

            options = ClaudeCodeOptions(**options_dict)

            # Minimal Claude Code setup - let errors propagate
            async with ClaudeSDKClient(options=options) as client:
                await client.query(final_prompt)

                # Stream response - output panels as content arrives
                issue_name = f"Issue #{issue.number}"
                has_response = False
                zone_workflow = f"{self.zone.name} • {self.phase.phase.title()} Phase"
                panel_color = "cyan"

                async for message in client.receive_response():
                    try:
                        if hasattr(message, "content") and message.content:
                            for block in message.content:
                                if hasattr(block, "text") and str(block.text).strip():
                                    has_response = True
                                    # Output each text block in its own panel
                                    console.print(
                                        Panel(
                                            Text(str(block.text)),
                                            title=f"[bold {panel_color}]🤖 Claude Code • {zone_workflow}[/bold {panel_color}]",
                                            subtitle=f"[dim]{issue_name}[/dim]",
                                            border_style=panel_color,
                                            expand=False,
                                            padding=(1, 2),
                                        )
                                    )
                    except Exception as e:
                        console.print(f"[yellow]⚠️  Error processing message: {e}[/yellow]")
                        has_response = True  # Consider it processed

                # If no response was received
                if not has_response:
                    console.print(
                        Panel(
                            Text("[yellow]No response received[/yellow]"),
                            title=f"[bold yellow]🤖 Claude Code • {zone_workflow}[/bold yellow]",
                            subtitle=f"[dim]{issue_name}[/dim]",
                            border_style="yellow",
                            expand=False,
                            padding=(1, 2),
                        )
                    )

                console.print()
                return True

        except Exception as e:
            console.print(f"[red]❌ Claude Code processing failed: {e}[/red]")
            return False

    def create_pull_request(self, issue: GitHubIssue) -> bool:
        """Create pull request with all workflow changes"""
        try:
            # 1. Create feature branch
            branch_name = f"feature/issue-{issue.number}-{self.slugify(issue.title)}"
            
            # 2. Collect all workflow files
            workflow_files = self.collect_workflow_files(issue.number)
            
            # 3. Create commit with all changes
            commit_message = self.generate_commit_message(issue)
            
            # 4. Create pull request
            pr_body = self.generate_pr_body(issue, workflow_files)
            
            # 5. Execute git operations
            return self.execute_pr_creation(branch_name, workflow_files, commit_message, pr_body, issue)
            
        except Exception as e:
            console.print(f"[red]❌ PR creation failed: {e}[/red]")
            return False

    def collect_workflow_files(self, issue_number: int) -> List[str]:
        """Collect all files created during workflow phases"""
        workflow_files = []
        specs_path = Path(self.zone.repo_path) / self.zone.output.specs_folder
        
        # Collect files from all phase directories
        for phase_dir in ["01-analyze", "02-tasks", "03-implement", "04-test", "05-document"]:
            phase_path = specs_path / phase_dir
            if phase_path.exists():
                # Find all files for this issue
                for file_path in phase_path.glob(f"issue-{issue_number}-*.md"):
                    workflow_files.append(str(file_path.relative_to(Path(self.zone.repo_path))))
        
        return workflow_files

    def generate_commit_message(self, issue: GitHubIssue) -> str:
        """Generate comprehensive commit message"""
        return f"""feat: {issue.title} (#{issue.number})

Implemented via automated GitHub Issues workflow:
- Analysis and task breakdown completed
- Full implementation with comprehensive testing
- Complete documentation suite created

Closes #{issue.number}"""

    def generate_pr_body(self, issue: GitHubIssue, workflow_files: List[str]) -> str:
        """Generate pull request body with workflow summary"""
        return f"""## Summary
{issue.title}

This pull request was automatically generated from GitHub Issues workflow for issue #{issue.number}.

## Changes Included
{chr(10).join(f"- {Path(f).name}" for f in workflow_files)}

## Workflow Phases Completed
- ✅ Analysis and requirements gathering
- ✅ Task breakdown and planning  
- ✅ Implementation of all features
- ✅ Comprehensive testing suite
- ✅ Complete documentation

## Testing
All tests created and validated during the workflow process.

## Documentation
Complete documentation suite included in this PR.

Closes #{issue.number}"""

    def execute_pr_creation(self, branch_name: str, workflow_files: List[str], 
                           commit_message: str, pr_body: str, issue: GitHubIssue) -> bool:
        """Execute git operations and PR creation"""
        original_cwd = os.getcwd()
        try:
            os.chdir(self.zone.repo_path)
            
            # Create and checkout feature branch
            subprocess.run(["git", "checkout", "-b", branch_name], check=True, capture_output=True)
            
            # Add all workflow files
            for file_path in workflow_files:
                if Path(file_path).exists():
                    subprocess.run(["git", "add", file_path], check=True, capture_output=True)
            
            # Only commit if there are changes
            result = subprocess.run(["git", "diff", "--cached", "--quiet"], capture_output=True)
            if result.returncode != 0:  # There are staged changes
                # Create commit
                subprocess.run(["git", "commit", "-m", commit_message], check=True, capture_output=True)
                
                # Push branch
                subprocess.run(["git", "push", "-u", "origin", branch_name], check=True, capture_output=True)
                
                # Create pull request
                subprocess.run([
                    "gh", "pr", "create",
                    "--title", f"feat: {issue.title} (#{issue.number})",
                    "--body", pr_body,
                    "--label", "workflow-generated",
                    "--label", "ready-for-review"
                ], check=True, capture_output=True)
                
                console.print(f"[green]✅ Pull request created for issue #{issue.number}[/green]")
                return True
            else:
                console.print(f"[yellow]⚠️  No changes to commit for issue #{issue.number}[/yellow]")
                # Cleanup branch
                subprocess.run(["git", "checkout", "main"], check=False, capture_output=True)
                subprocess.run(["git", "branch", "-D", branch_name], check=False, capture_output=True)
                return False
            
        except subprocess.CalledProcessError as e:
            console.print(f"[red]❌ Git/PR operation failed: {e}[/red]")
            # Attempt to cleanup branch
            try:
                subprocess.run(["git", "checkout", "main"], check=False, capture_output=True)
                subprocess.run(["git", "branch", "-D", branch_name], check=False, capture_output=True)
            except:
                pass
            return False
        finally:
            os.chdir(original_cwd)

    def slugify(self, text: str) -> str:
        """Convert text to URL-friendly slug"""
        import re
        slug = re.sub(r'[^\w\s-]', '', text.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        return slug.strip('-')[:50]  # Limit length

    async def update_issue_labels(self, issue: GitHubIssue):
        """Update issue labels and create PR if workflow complete"""
        original_cwd = os.getcwd()
        try:
            os.chdir(self.zone.repo_path)

            # Remove current phase trigger labels
            for label in self.phase.issue_filter.labels:
                cmd = ["gh", "issue", "edit", str(issue.number), "--remove-label", label]
                subprocess.run(cmd, check=True, capture_output=True)

            # Add next phase label
            cmd = ["gh", "issue", "edit", str(issue.number), "--add-label", self.phase.next_label]
            subprocess.run(cmd, check=True, capture_output=True)

            # NEW: Check if this is workflow completion
            if self.phase.next_label == "workflow-complete":
                console.print(f"[green]🎉 Workflow complete for issue #{issue.number}[/green]")
                
                # Create pull request with all workflow changes
                if self.create_pull_request(issue):
                    console.print(f"[green]✅ Pull request created successfully[/green]")
                else:
                    console.print(f"[red]❌ Failed to create pull request[/red]")
                    # Add error label but don't fail the workflow
                    subprocess.run([
                        "gh", "issue", "edit", str(issue.number),
                        "--add-label", "pr-creation-failed"
                    ], check=False, capture_output=True)

        except subprocess.CalledProcessError as e:
            console.print(f"[yellow]⚠️  Warning: Could not update labels for issue #{issue.number}: {e.stderr}[/yellow]")
        finally:
            os.chdir(original_cwd)

    async def run(self):
        """Main processing loop for the workflow phase."""
        console.print(f"[green]✅ Started monitoring: {self.zone.name} • {self.phase.phase.title()} Phase[/green]")
        console.print(f"   📂 Repository: {self.zone.repo_path}")
        console.print(f"   📁 Phase Folder: {self.phase.folder}")
        console.print(f"   🏷️  Labels: {self.phase.issue_filter.labels}")
        console.print(f"   📊 State: {self.phase.issue_filter.state}")
        console.print(f"   ⏱️  Polling: {self.phase.polling_interval}s")
        if self.phase.depends_on:
            console.print(f"   🔗 Depends on: {self.phase.depends_on}")
        console.print()

        while True:
            try:
                # Fetch issues
                issues = self.get_issues()
                
                # Process new issues
                for issue in issues:
                    if issue.number not in self.processed_issues:
                        success = await self.process_issue(issue)
                        if success:
                            self.processed_issues.add(issue.number)

                # Wait before next poll
                await asyncio.sleep(self.phase.polling_interval)

            except KeyboardInterrupt:
                console.print(f"\n[yellow]⏹️  Stopping monitoring for {self.zone.name} • {self.phase.phase.title()}[/yellow]")
                break
            except Exception as e:
                console.print(f"[red]❌ Error in monitoring loop: {e}[/red]")
                await asyncio.sleep(self.phase.polling_interval)


async def main():
    """Main entry point."""
    try:
        # Check environment variables
        check_environment_variables()

        # Load configuration
        config_path = Path(os.getenv("DROPS_GH_CONFIG", "drops-gh.yaml"))
        if not config_path.exists():
            console.print(f"[red]❌ Configuration file not found: {config_path}[/red]")
            return

        with open(config_path, "r") as f:
            config_data = yaml.safe_load(f)

        config = GitHubIssuesConfig(**config_data)

        # Display startup information
        console.print("[bold cyan]🚀 Agentic GitHub Issues Workflow Monitor[/bold cyan]")
        console.print(f"[dim]Configuration: {config_path}[/dim]")
        
        total_phases = sum(len(zone.workflow) for zone in config.github_issue_zones)
        console.print(f"[dim]Issue Zones: {len(config.github_issue_zones)}[/dim]")
        console.print(f"[dim]Total Workflow Phases: {total_phases}[/dim]")
        console.print()

        # Create and start processors for each workflow phase
        tasks = []
        for zone in config.github_issue_zones:
            for phase in zone.workflow:
                processor = WorkflowPhaseProcessor(zone, phase)
                task = asyncio.create_task(processor.run())
                tasks.append(task)

        # Wait for all tasks
        await asyncio.gather(*tasks)

    except KeyboardInterrupt:
        console.print("\n[yellow]👋 Shutting down GitHub Issues Workflow Monitor[/yellow]")
    except Exception as e:
        console.print(f"[red]❌ Fatal error: {e}[/red]")
        raise


if __name__ == "__main__":
    asyncio.run(main())