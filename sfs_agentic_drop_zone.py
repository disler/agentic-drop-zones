#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pydantic",
#     "watchdog",
#     "pyyaml",
#     "python-dotenv",
#     "rich",
#     "anthropic",
# ]
# ///

"""Agentic Drop Zone - File monitoring and processing system."""

import asyncio
import logging
import os
import yaml
from enum import Enum
from pathlib import Path
from typing import Any, Optional, Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.text import Text
from watchdog.observers import Observer
from watchdog.events import (
    FileSystemEventHandler,
    FileSystemEvent,
    EVENT_TYPE_CREATED,
    EVENT_TYPE_MODIFIED,
    EVENT_TYPE_DELETED,
    EVENT_TYPE_MOVED,
)
# Removed claude_code_sdk import - now using Claude CLI directly

# Load environment variables
load_dotenv()

# Constants
FILE_PATH_PLACEHOLDER = "[[FILE_PATH]]"


# Environment variable checks
def check_environment_variables():
    """Check for required environment variables at startup."""
    required_vars = {
        # No required environment variables - Claude CLI uses its own authentication
    }

    optional_vars = {
        "CLAUDE_CODE_PATH": "Optional - path to Claude CLI executable (defaults to 'claude')",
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


class EventType(str, Enum):
    """Supported file system event types."""

    CREATED = "created"
    MODIFIED = "modified"
    DELETED = "deleted"
    MOVED = "moved"


class AgentType(str, Enum):
    """Supported agent types."""

    CLAUDE_CODE = "claude_code"
    GEMINI_CLI = "gemini_cli"
    CODEX_CLI = "codex_cli"


class PromptArgs(BaseModel):
    """Arguments for prompt processing."""

    reusable_prompt: str = Field(description="Path to the reusable prompt file")
    file_path: str = Field(description="Path to the file being processed")
    model: Optional[str] = Field(
        default=None, description="Model to use for processing"
    )
    mcp_server_file: Optional[str] = Field(
        default=None, description="Path to MCP server configuration file (JSON or YAML)"
    )
    zone_name: Optional[str] = Field(default=None, description="Name of the drop zone")
    zone_color: Optional[str] = Field(
        default="cyan", description="Color for the drop zone"
    )
    working_dir: Optional[str] = Field(
        default=None, description="Working directory for agent execution"
    )


class DropZone(BaseModel):
    """Configuration for a single drop zone."""

    name: str = Field(description="Name of the drop zone")
    file_patterns: list[str] = Field(description="File patterns to watch (e.g., *.txt)")
    reusable_prompt: str = Field(
        description="Path to the reusable prompt file (e.g., .claude/commands/echo.md)"
    )
    zone_dirs: list[str] = Field(
        description="List of directories to monitor (supports * wildcard)"
    )
    events: list[EventType] = Field(
        default=[EventType.CREATED], description="Event types to respond to"
    )
    agent: AgentType = Field(
        default=AgentType.CLAUDE_CODE, description="Agent type to use for processing"
    )
    model: Optional[str] = Field(
        default="sonnet",
        description="Model to use for Claude Code (e.g., 'sonnet', 'opus', 'haiku')",
    )
    mcp_server_file: Optional[str] = Field(
        default=None, description="Path to MCP server configuration file (JSON or YAML)"
    )
    color: Optional[str] = Field(
        default="cyan",
        description="Color for console output (e.g., 'red', 'blue', 'green', 'cyan', 'yellow', 'magenta')",
    )
    create_zone_dir_if_not_exists: bool = Field(
        default=False,
        description="Create zone directory if it doesn't exist (non-glob patterns only)",
    )
    working_dir: Optional[str] = Field(
        default=None,
        description="Working directory for agent execution. If not set, defaults to the first zone_dir",
    )

    @field_validator("zone_dirs")
    @classmethod
    def validate_zone_dirs(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("zone_dirs must contain at least one directory")
        return v

    @field_validator("events")
    @classmethod
    def validate_events(cls, v: list[EventType]) -> list[EventType]:
        if not v:
            raise ValueError("events must contain at least one event type")
        return v


class DropsConfig(BaseModel):
    """Root configuration for all drop zones."""

    drop_zones: list[DropZone] = Field(description="List of configured drop zones")


class Agents:
    """Agent implementations for processing drop zone files."""

    @staticmethod
    def build_prompt(reusable_prompt_path: str, file_path: str, working_dir: Optional[str] = None) -> str:
        """Build the full prompt by loading from file and replacing variables.

        Args:
            reusable_prompt_path: Path to the prompt file
            file_path: Path to the dropped file being processed
            working_dir: Working directory for agent execution

        Returns:
            The constructed prompt with variables replaced

        Raises:
            FileNotFoundError: If the prompt file doesn't exist
            Exception: If unable to read the prompt file
        """
        prompt_path = Path(reusable_prompt_path)

        # Ensure prompt file exists
        if not prompt_path.exists():
            error_msg = f"Reusable prompt file not found: {reusable_prompt_path}"
            console.print(f"[bold red]❌ {error_msg}[/bold red]")
            raise FileNotFoundError(error_msg)

        if not prompt_path.is_file():
            error_msg = f"Reusable prompt path is not a file: {reusable_prompt_path}"
            console.print(f"[bold red]❌ {error_msg}[/bold red]")
            raise ValueError(error_msg)

        # Load prompt from file
        console.print(f"[dim]   Loading prompt: {reusable_prompt_path}[/dim]")
        try:
            prompt_content = prompt_path.read_text()
        except Exception as e:
            error_msg = f"Failed to read prompt file {reusable_prompt_path}: {e}"
            console.print(f"[bold red]❌ {error_msg}[/bold red]")
            raise Exception(error_msg) from e

        # Add working directory enforcement if specified
        if working_dir:
            working_dir_enforcement_path = Path(".claude/working-directory-enforcement.md")
            if working_dir_enforcement_path.exists():
                try:
                    working_dir_content = working_dir_enforcement_path.read_text()
                    # Replace working directory placeholder
                    working_dir_content = working_dir_content.replace("[[WORKING_DIR]]", working_dir)
                    # Prepend working directory enforcement to the prompt
                    prompt_content = working_dir_content + "\n\n" + prompt_content
                    console.print(f"[dim]   Added working directory enforcement: {working_dir}[/dim]")
                except Exception as e:
                    console.print(f"[yellow]⚠️ Failed to load working directory enforcement: {e}[/yellow]")

        # Replace FILE_PATH_PLACEHOLDER with actual file path
        if FILE_PATH_PLACEHOLDER in prompt_content:
            prompt_content = prompt_content.replace(FILE_PATH_PLACEHOLDER, file_path)

        return prompt_content

    @staticmethod
    async def prompt_claude_api_direct(args: PromptArgs) -> None:
        """Process a file using Anthropic API directly (fallback for container environments)."""
        # Build full prompt using the build_prompt method
        full_prompt = Agents.build_prompt(args.reusable_prompt, args.file_path, args.working_dir)

        console.print(f"[cyan]ℹ️  Processing prompt with Anthropic API (direct)...[/cyan]")
        if args.model:
            console.print(f"[dim]   Model: {args.model}[/dim]")

        try:
            # Import anthropic here to avoid dependency issues if not available
            try:
                import anthropic
            except ImportError:
                console.print("[red]❌ Anthropic library not available. Install with: pip install anthropic[/red]")
                return

            # Get API key from environment
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                console.print("[red]❌ ANTHROPIC_API_KEY environment variable not set[/red]")
                return

            # Initialize client
            client = anthropic.Anthropic(api_key=api_key)

            # Map model names
            model_map = {
                "sonnet": "claude-3-5-sonnet-20241022",
                "haiku": "claude-3-5-haiku-20241022",
                "opus": "claude-3-opus-20240229"
            }
            
            model_name = model_map.get(args.model or "sonnet", "claude-3-5-sonnet-20241022")
            console.print(f"[dim]   Using API model: {model_name}[/dim]")

            # Make API call
            response = client.messages.create(
                model=model_name,
                max_tokens=4096,
                messages=[
                    {"role": "user", "content": full_prompt}
                ]
            )

            # Process the response
            if response.content:
                file_name = Path(args.file_path).name
                zone_workflow = (
                    f"{args.zone_name} Workflow" if args.zone_name else "Workflow"
                )
                panel_color = args.zone_color or "cyan"

                # Extract text content
                content_text = ""
                for content_block in response.content:
                    if hasattr(content_block, 'text'):
                        content_text += content_block.text

                if content_text:
                    # Split output into chunks for better display
                    chunks = content_text.split('\n\n')  # Split on double newlines
                    for chunk in chunks:
                        if chunk.strip():
                            console.print(
                                Panel(
                                    Text(chunk.strip()),
                                    title=f"[bold {panel_color}]🤖 Claude API • {zone_workflow}[/bold {panel_color}]",
                                    subtitle=f"[dim]{file_name}[/dim]",
                                    border_style=panel_color,
                                    expand=False,
                                    padding=(1, 2),
                                )
                            )
                else:
                    console.print(f"[yellow]⚠️ No text content in API response[/yellow]")
            else:
                console.print(f"[yellow]⚠️ No response content from API[/yellow]")

        except Exception as e:
            console.print(f"[red]❌ Error calling Anthropic API: {e}[/red]")

    @staticmethod
    async def prompt_claude_code(args: PromptArgs) -> None:
        """Process a file using Claude Code CLI directly (not SDK)."""
        # Build full prompt using the build_prompt method
        full_prompt = Agents.build_prompt(args.reusable_prompt, args.file_path, args.working_dir)

        console.print(f"[cyan]ℹ️  Processing prompt with Claude Code CLI...[/cyan]")
        if args.model:
            console.print(f"[dim]   Model: {args.model}[/dim]")

        # Check if we're in a container environment
        is_container = os.path.exists('/.dockerenv') or os.getenv('CI') == 'true'
        
        if is_container:
            console.print(f"[dim]   Container environment detected, trying CLI first with mounted auth[/dim]")
            # Try CLI first with mounted authentication, fall back to API if it fails

        # Get CLI path from environment or use default
        # In container, Claude is installed in claudeuser's local bin, override .env setting
        if is_container:
            cli_path = "/home/claudeuser/.local/bin/claude"
            console.print(f"[dim]   DEBUG: Container mode - forcing CLI path to {cli_path}[/dim]")
        else:
            cli_path = os.getenv("CLAUDE_CODE_PATH", "claude")
            console.print(f"[dim]   DEBUG: Host mode - using CLI path {cli_path}[/dim]")

        # Build command with flags for Claude CLI
        cmd = [
            cli_path,
            "--print",  # Non-interactive mode
            "--dangerously-skip-permissions",  # Bypass permission prompts
            "--output-format", "text"  # Text output format
        ]

        # Add model if specified
        if args.model:
            # Claude CLI doesn't have a direct model flag, but we can include it in the prompt
            console.print(f"[dim]   Using model preference: {args.model}[/dim]")

        # Add MCP server file if specified
        if args.mcp_server_file:
            console.print(f"[dim]   MCP config: {args.mcp_server_file}[/dim]")
            # Note: MCP servers are typically configured in Claude CLI config, not passed as flags

        console.print(f"[dim]   Command: {cli_path} --print --dangerously-skip-permissions[/dim]")
        console.print(f"[dim]   DEBUG: is_container={is_container}, cli_path={cli_path}[/dim]")

        try:
            # Try using regular subprocess first to see if it works
            import subprocess
            
            # Prepare environment with all necessary variables
            env = os.environ.copy()
            
            # Ensure HOME and USER are set (required for Claude authentication)
            if 'HOME' not in env:
                env['HOME'] = os.path.expanduser('~')
            if 'USER' not in env:
                env['USER'] = os.getenv('USER', 'unknown')
            
            # Ensure XDG directories are set (used by some applications for config)
            if 'XDG_CONFIG_HOME' not in env:
                env['XDG_CONFIG_HOME'] = os.path.join(env['HOME'], '.config')
            if 'XDG_DATA_HOME' not in env:
                env['XDG_DATA_HOME'] = os.path.join(env['HOME'], '.local', 'share')
            if 'XDG_CACHE_HOME' not in env:
                env['XDG_CACHE_HOME'] = os.path.join(env['HOME'], '.cache')
            
            # Force non-interactive mode
            env['TERM'] = 'dumb'
            env['DEBIAN_FRONTEND'] = 'noninteractive'
            env['CI'] = 'true'
            
            # Set working directory for Claude CLI context
            if args.working_dir:
                env['PWD'] = args.working_dir
            
            console.print(f"[dim]   Environment: HOME={env.get('HOME', 'not set')}, USER={env.get('USER', 'not set')}[/dim]")
            
            # Check if Claude config files are accessible
            claude_config = os.path.join(env['HOME'], '.claude.json')
            claude_creds = os.path.join(env['HOME'], '.claude', '.credentials.json')
            console.print(f"[dim]   Claude config exists: {os.path.exists(claude_config)}[/dim]")
            console.print(f"[dim]   Claude credentials exist: {os.path.exists(claude_creds)}[/dim]")
            
            console.print(f"[dim]   Using synchronous subprocess instead of asyncio[/dim]")
            
            # Break out of uv environment and run Claude CLI in user's shell context
            # Use bash to ensure we're running in the user's actual shell environment
            shell_cmd = [
                '/bin/bash', '-c', 
                f'cd "{args.working_dir if args.working_dir else os.getcwd()}" && {" ".join(cmd)}'
            ]
            
            console.print(f"[dim]   Shell command: {shell_cmd[2]}[/dim]")
            
            # Use regular subprocess with shell context and timeout
            try:
                result = subprocess.run(
                    shell_cmd,
                    input=full_prompt,
                    text=True,
                    capture_output=True,
                    env=env,
                    cwd=None,  # Let bash handle the directory change
                    timeout=120  # 2 minute timeout
                )
            except subprocess.TimeoutExpired:
                console.print("[red]⚠️ Claude CLI timed out after 2 minutes[/red]")
                if is_container:
                    console.print("[yellow]⚠️ Container CLI timeout, falling back to API...[/yellow]")
                    return await Agents.prompt_claude_api_direct(args)
                else:
                    console.print("[yellow]⚠️ This may indicate an authentication or configuration issue.[/yellow]")
                    return
            
            # Process the results
            stdout = result.stdout
            stderr = result.stderr
            return_code = result.returncode

            # Prepare for display
            file_name = Path(args.file_path).name
            zone_workflow = (
                f"{args.zone_name} Workflow" if args.zone_name else "Workflow"
            )
            panel_color = args.zone_color or "cyan"

            # Process stdout
            if stdout:
                output = stdout.strip()
                if output:
                    # Split output into chunks for better display
                    chunks = output.split('\n\n')  # Split on double newlines
                    for chunk in chunks:
                        if chunk.strip():
                            console.print(
                                Panel(
                                    Text(chunk.strip()),
                                    title=f"[bold {panel_color}]🤖 Claude Code • {zone_workflow}[/bold {panel_color}]",
                                    subtitle=f"[dim]{file_name}[/dim]",
                                    border_style=panel_color,
                                    expand=False,
                                    padding=(1, 2),
                                )
                            )

            # Process stderr if there are errors
            if stderr:
                error_output = stderr.strip()
                if error_output and "Credit balance is too low" in error_output:
                    console.print(
                        Panel(
                            Text(f"[red]Authentication Error: {error_output}[/red]"),
                            title=f"[bold red]🤖 Claude Code • {zone_workflow}[/bold red]",
                            subtitle=f"[dim]{file_name}[/dim]",
                            border_style="red",
                            expand=False,
                            padding=(1, 2),
                        )
                    )
                elif error_output:
                    console.print(f"[yellow]⚠️ Claude CLI stderr: {error_output}[/yellow]")

            # Check return code and handle container fallback
            if return_code != 0:
                console.print(f"[yellow]⚠️ Claude CLI exited with code {return_code}[/yellow]")
                if is_container:
                    console.print("[yellow]⚠️ Container CLI failed, falling back to API...[/yellow]")
                    return await Agents.prompt_claude_api_direct(args)

            # If no output was received, show a message or fallback in container
            if not stdout or not stdout.strip():
                if is_container:
                    console.print("[yellow]⚠️ No CLI output in container, falling back to API...[/yellow]")
                    return await Agents.prompt_claude_api_direct(args)
                else:
                    console.print(
                        Panel(
                            Text("[yellow]No response received from Claude CLI[/yellow]"),
                            title=f"[bold yellow]🤖 Claude Code • {zone_workflow}[/bold yellow]",
                            subtitle=f"[dim]{file_name}[/dim]",
                            border_style="yellow",
                            expand=False,
                        padding=(1, 2),
                    )
                )

        except FileNotFoundError:
            console.print(
                f"[bold red]❌ Claude CLI not found at '{cli_path}'[/bold red]"
            )
            console.print(
                "[yellow]Please install Claude CLI or set CLAUDE_CODE_PATH environment variable[/yellow]"
            )
        except Exception as e:
            console.print(f"[bold red]❌ Error running Claude CLI: {e}[/bold red]")

        console.print()

    @staticmethod
    async def prompt_gemini_cli(args: PromptArgs) -> None:
        """Process a file using Gemini CLI."""
        # Build full prompt using the build_prompt method
        full_prompt = Agents.build_prompt(args.reusable_prompt, args.file_path, args.working_dir)

        console.print(f"[green]ℹ️  Processing prompt with Gemini CLI...[/green]")
        if args.model:
            console.print(f"[dim]   Model: {args.model}[/dim]")

        # Get CLI path from environment or use default
        gemini_path = os.getenv("GEMINI_CLI_PATH", "gemini")

        # Build command with flags
        cmd = [
            gemini_path,
            "--yolo",      # Auto-approve all tool calls
            "--sandbox",   # Enable sandboxing by default
            "-m", args.model or "gemini-2.5-pro",  # Model
            "-p", full_prompt  # Non-interactive prompt
        ]

        console.print(f"[dim]   Command: {' '.join(cmd[:4])}...[/dim]")

        try:
            # Create subprocess with asyncio
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=os.environ.copy()  # Pass environment variables
            )

            # Prepare for streaming display
            file_name = Path(args.file_path).name
            zone_workflow = (
                f"{args.zone_name} Workflow" if args.zone_name else "Workflow"
            )
            panel_color = args.zone_color or "green"
            has_output = False

            async def read_stream(stream, is_stderr=False):
                """Read and display stream output line by line."""
                nonlocal has_output
                while True:
                    line = await stream.readline()
                    if not line:
                        break
                    
                    decoded = line.decode('utf-8', errors='replace').rstrip()
                    if decoded:  # Only process non-empty lines
                        has_output = True
                        # Print each line in its own panel
                        console.print(
                            Panel(
                                Text(decoded),
                                title=f"[bold {panel_color}]🤖 Gemini CLI • {zone_workflow}[/bold {panel_color}]",
                                subtitle=f"[dim]{file_name}[/dim]",
                                border_style=panel_color,
                                expand=False,
                                padding=(1, 2),
                            )
                        )

            # Handle both streams concurrently
            await asyncio.gather(
                read_stream(process.stdout, is_stderr=False),
                read_stream(process.stderr, is_stderr=True)
            )

            # Wait for process to complete
            return_code = await process.wait()
            
            # Print completion status if needed
            if return_code != 0:
                console.print(
                    f"\n[yellow]⚠️ Process exited with code {return_code}[/yellow]"
                )
            
            # If no output was received, show a message
            if not has_output:
                console.print(
                    Panel(
                        "[yellow]No output received[/yellow]",
                        title=f"[bold yellow]🤖 Gemini CLI • {zone_workflow}[/bold yellow]",
                        subtitle=f"[dim]{file_name}[/dim]",
                        border_style="yellow",
                        expand=False,
                        padding=(1, 2),
                    )
                )

        except FileNotFoundError:
            console.print(
                f"[bold red]❌ Gemini CLI not found at '{gemini_path}'[/bold red]"
            )
            console.print(
                "[yellow]Please install Gemini CLI: npm install -g @google/gemini-cli[/yellow]"
            )
            console.print(
                "[dim]Or set GEMINI_CLI_PATH environment variable to the correct path[/dim]"
            )
        except Exception as e:
            console.print(f"[bold red]❌ Error running Gemini CLI: {e}[/bold red]")

        console.print()

    @staticmethod
    async def prompt_codex_cli(args: PromptArgs) -> None:
        """Process a file using Codex CLI."""
        # Build full prompt using the build_prompt method
        full_prompt = Agents.build_prompt(args.reusable_prompt, args.file_path, args.working_dir)

        # TODO: Implement Codex CLI integration
        raise NotImplementedError("Codex CLI agent not yet implemented")

    @staticmethod
    async def process_with_agent(agent: AgentType, args: PromptArgs) -> None:
        """Route to appropriate agent based on type."""
        try:
            if agent == AgentType.CLAUDE_CODE:
                await Agents.prompt_claude_code(args)
            elif agent == AgentType.GEMINI_CLI:
                await Agents.prompt_gemini_cli(args)
            elif agent == AgentType.CODEX_CLI:
                await Agents.prompt_codex_cli(args)
            else:
                raise ValueError(f"Unknown agent type: {agent}")
        except Exception as e:
            console.print(f"[bold red]❌ Agent processing failed: {e}[/bold red]")


class DropZoneHandler(FileSystemEventHandler):
    """Handle file system events in the drop zone."""

    def __init__(self, drop_zone: DropZone):
        self.drop_zone = drop_zone
        super().__init__()

    def _should_process_event(self, event_type: str) -> bool:
        """Check if this event type should be processed."""
        event_map = {
            EVENT_TYPE_CREATED: EventType.CREATED,
            EVENT_TYPE_MODIFIED: EventType.MODIFIED,
            EVENT_TYPE_DELETED: EventType.DELETED,
            EVENT_TYPE_MOVED: EventType.MOVED,
        }
        return event_map.get(event_type) in self.drop_zone.events

    def on_created(self, event: FileSystemEvent) -> None:
        """Handle file creation events."""
        if not event.is_directory and self._should_process_event(EVENT_TYPE_CREATED):
            console.print(f"[green]✨ File created: {event.src_path}[/green]")
            self.process_file(event.src_path)

    def on_modified(self, event: FileSystemEvent) -> None:
        """Handle file modification events."""
        if not event.is_directory and self._should_process_event(EVENT_TYPE_MODIFIED):
            console.print(f"[yellow]📝 File modified: {event.src_path}[/yellow]")
            self.process_file(event.src_path)

    def on_deleted(self, event: FileSystemEvent) -> None:
        """Handle file deletion events."""
        if not event.is_directory and self._should_process_event(EVENT_TYPE_DELETED):
            console.print(f"[red]🗑️  File deleted: {event.src_path}[/red]")
            self.process_file(event.src_path)

    def on_moved(self, event: FileSystemEvent) -> None:
        """Handle file move events."""
        if not event.is_directory and self._should_process_event(EVENT_TYPE_MOVED):
            console.print(
                f"[blue]📦 File moved: {event.src_path} -> {event.dest_path}[/blue]"
            )
            self.process_file(
                event.dest_path if hasattr(event, "dest_path") else event.src_path
            )

    def process_file(self, file_path: str) -> None:
        """Process a file that has been added or modified."""
        path = Path(file_path)

        # Check if file matches any of the configured patterns
        if not any(path.match(pattern) for pattern in self.drop_zone.file_patterns):
            # Silent return - no need to log non-matching files
            return

        # Exclude temporary files and system files
        filename = path.name
        if (filename.startswith('.') or          # Hidden files (like .conform.*)
            '.tmp' in filename or                # Temporary files
            filename.startswith('~') or          # Backup files
            'conform' in filename.lower()):      # Conform temporary files
            console.print(f"[dim]⏭️  Skipping temporary/system file: {filename}[/dim]")
            return

        # Determine working directory (use working_dir if set, otherwise use first zone_dir)
        working_dir = self.drop_zone.working_dir
        if not working_dir and self.drop_zone.zone_dirs:
            # Default to first zone directory if no working_dir specified
            working_dir = self.drop_zone.zone_dirs[0]

        zone_color = self.drop_zone.color or "green"
        console.print(
            f"\n[bold {zone_color}]📁 Drop Zone: {self.drop_zone.name}[/bold {zone_color}]"
        )
        console.print(f"[yellow]   File: {file_path}[/yellow]")
        console.print(f"[dim]   Agent: {self.drop_zone.agent}[/dim]")
        console.print(f"[dim]   Prompt: {self.drop_zone.reusable_prompt}[/dim]")
        if self.drop_zone.model:
            console.print(f"[dim]   Model: {self.drop_zone.model}[/dim]")
        if self.drop_zone.mcp_server_file:
            console.print(f"[dim]   MCP: {self.drop_zone.mcp_server_file}[/dim]")
        if working_dir:
            console.print(f"[dim]   Working Dir: {working_dir}[/dim]")

        # Create PromptArgs
        prompt_args = PromptArgs(
            reusable_prompt=self.drop_zone.reusable_prompt,
            file_path=file_path,
            model=self.drop_zone.model,
            mcp_server_file=self.drop_zone.mcp_server_file,
            zone_name=self.drop_zone.name,
            zone_color=self.drop_zone.color,
            working_dir=working_dir,
        )

        # Run the agent in a new event loop since watchdog runs in a different thread
        asyncio.run(Agents.process_with_agent(self.drop_zone.agent, prompt_args))


class AgenticDropZone:
    """Main application class for the Agentic Drop Zone."""

    def __init__(self, config_file: Path = Path("drops.yaml")):
        self.config_file = config_file
        self.config: Optional[DropsConfig] = None
        self.observers: list[Observer] = []
        self.base_path = Path.cwd()

    def load_config(self) -> None:
        """Load configuration from YAML file."""
        try:
            if not self.config_file.exists():
                error_msg = f"Configuration file not found: {self.config_file}"
                console.print(f"[bold red]❌ {error_msg}[/bold red]")
                raise FileNotFoundError(error_msg)

            with open(self.config_file, "r") as f:
                data = yaml.safe_load(f)

            self.config = DropsConfig(**data)
            console.print(
                f"[green]✅ Loaded configuration from {self.config_file}[/green]"
            )
            console.print(
                f"[cyan]   Found {len(self.config.drop_zones)} drop zone(s)[/cyan]"
            )
        except FileNotFoundError:
            raise
        except Exception as e:
            console.print(f"[bold red]❌ Error loading configuration: {e}[/bold red]")
            raise

    def _expand_zone_dirs(self, drop_zone: DropZone) -> list[Path]:
        """Expand zone_dirs patterns to actual directories."""
        expanded_dirs = []

        for zone_dir in drop_zone.zone_dirs:
            if "*" in zone_dir:
                # Simple wildcard support - just use the pattern as-is
                matching_dirs = list(self.base_path.glob(zone_dir))
                # Filter to only directories
                matching_dirs = [d for d in matching_dirs if d.is_dir()]
                if matching_dirs:
                    expanded_dirs.extend(matching_dirs)
                    console.print(
                        f"[dim]   Pattern '{zone_dir}' matched {len(matching_dirs)} directories: {[d.name for d in matching_dirs]}[/dim]"
                    )
                else:
                    console.print(
                        f"[yellow]⚠️  Pattern '{zone_dir}' matched no directories[/yellow]"
                    )
            else:
                # Direct directory path (non-glob)
                dir_path = self.base_path / zone_dir
                if dir_path.exists() and dir_path.is_dir():
                    expanded_dirs.append(dir_path)
                elif not dir_path.exists():
                    # Directory doesn't exist
                    if drop_zone.create_zone_dir_if_not_exists:
                        # Create the directory
                        try:
                            dir_path.mkdir(parents=True, exist_ok=True)
                            console.print(
                                f"[green]✅ Created zone directory: {dir_path}[/green]"
                            )
                            expanded_dirs.append(dir_path)
                        except Exception as e:
                            console.print(
                                f"[bold red]❌ Failed to create directory {dir_path}: {e}[/bold red]"
                            )
                    else:
                        # Log error and ask user to create it
                        console.print(
                            f"[bold red]❌ Zone directory does not exist: {dir_path}[/bold red]"
                        )
                        console.print(
                            f"[yellow]   Please create the directory manually: mkdir -p {dir_path}[/yellow]"
                        )
                        console.print(
                            f"[dim]   Or set 'create_zone_dir_if_not_exists: true' in drops.yaml for zone '{drop_zone.name}'[/dim]"
                        )
                else:
                    console.print(
                        f"[yellow]⚠️  Path exists but is not a directory: {dir_path}[/yellow]"
                    )

        return expanded_dirs

    def start(self) -> None:
        """Start monitoring all configured drop zones."""
        if not self.config:
            raise RuntimeError("Configuration not loaded. Call load_config() first.")

        for drop_zone in self.config.drop_zones:
            # Expand zone_dirs patterns
            zone_paths = self._expand_zone_dirs(drop_zone)

            if not zone_paths:
                console.print(
                    f"[yellow]⚠️  No valid directories found for drop zone '{drop_zone.name}'[/yellow]"
                )
                continue

            # Create observer for each directory
            for zone_path in zone_paths:
                observer = Observer()
                handler = DropZoneHandler(drop_zone)

                # Schedule non-recursive watching
                observer.schedule(handler, str(zone_path), recursive=False)
                observer.start()
                self.observers.append(observer)

                zone_color = drop_zone.color or "green"
                console.print(
                    f"\n[bold {zone_color}]✅ Started monitoring drop zone: {drop_zone.name}[/bold {zone_color}]"
                )
                console.print(f"[cyan]   📂 Path: {zone_path}[/cyan]")
                console.print(f"[dim]   - Patterns: {drop_zone.file_patterns}[/dim]")
                console.print(
                    f"[dim]   - Events: {[e.value for e in drop_zone.events]}[/dim]"
                )
                console.print(f"[dim]   - Prompt: {drop_zone.reusable_prompt}[/dim]")
                if drop_zone.model:
                    console.print(f"[dim]   - Model: {drop_zone.model}[/dim]")
                if drop_zone.mcp_server_file:
                    console.print(f"[dim]   - MCP: {drop_zone.mcp_server_file}[/dim]")

        if self.observers:
            console.print(
                f"\n[bold cyan]🎯 Total observers started: {len(self.observers)}[/bold cyan]"
            )
            console.print("[dim]Press Ctrl+C to stop...[/dim]\n")
        else:
            console.print(
                "[bold red]⚠️ No observers started. Check your configuration.[/bold red]"
            )

    def stop(self) -> None:
        """Stop monitoring all drop zones."""
        for observer in self.observers:
            observer.stop()

        for observer in self.observers:
            observer.join()

        console.print(f"[yellow]🛑 Stopped {len(self.observers)} observer(s)[/yellow]")
        self.observers.clear()

    async def run(self) -> None:
        """Run the drop zone monitor."""
        self.load_config()
        self.start()
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            console.print("\n[yellow]⚡ Received interrupt signal[/yellow]")
        finally:
            self.stop()


async def main():
    """Main entry point."""
    # Display startup banner
    console.print("\n[bold cyan]═══════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]      🚀 Agentic Drop Zone 🚀[/bold cyan]")
    console.print("[bold cyan]═══════════════════════════════════════[/bold cyan]\n")

    # Check environment variables
    check_environment_variables()

    drop_zone = AgenticDropZone(config_file=Path("drops.yaml"))
    await drop_zone.run()


if __name__ == "__main__":
    asyncio.run(main())
