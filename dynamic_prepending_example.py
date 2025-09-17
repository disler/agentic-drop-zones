#!/usr/bin/env python3
"""
Dynamic Prepending Example for Workflow Mechanics

This demonstrates how the workflow-mechanics.md file would be dynamically
prepended to agent prompts at runtime, with variable substitution and
phase-specific mechanics selection.
"""

import re
from pathlib import Path
from typing import Dict, Any, Optional


class WorkflowMechanicsEngine:
    """Engine for loading and processing workflow mechanics."""
    
    def __init__(self, mechanics_file: Path):
        self.mechanics_file = mechanics_file
        self.mechanics_content = self._load_mechanics()
    
    def _load_mechanics(self) -> str:
        """Load the workflow mechanics content."""
        if not self.mechanics_file.exists():
            raise FileNotFoundError(f"Workflow mechanics file not found: {self.mechanics_file}")
        
        return self.mechanics_file.read_text()
    
    def compose_prompt(
        self,
        agent_business_logic: str,
        phase_config: Dict[str, Any],
        workflow_vars: Dict[str, str]
    ) -> str:
        """
        Compose the final prompt by prepending workflow mechanics to agent business logic.
        
        Args:
            agent_business_logic: The pure business logic from the agent file
            phase_config: Configuration for the current phase
            workflow_vars: Variables for substitution
            
        Returns:
            Complete prompt with mechanics + business logic
        """
        # 1. Determine phase position
        phase_position = self._determine_phase_position(phase_config)
        
        # 2. Select appropriate mechanics sections
        mechanics_sections = self._select_mechanics_sections(phase_position)
        
        # 3. Perform variable substitution
        processed_mechanics = self._substitute_variables(mechanics_sections, workflow_vars)
        
        # 4. Compose final prompt
        final_prompt = f"""# WORKFLOW MECHANICS (AUTOMATICALLY PREPENDED)

{processed_mechanics}

---

# AGENT BUSINESS LOGIC

{agent_business_logic}

---

**EXECUTION INSTRUCTIONS:**
1. Follow ALL workflow mechanics above (NON-NEGOTIABLE)
2. Execute the agent business logic
3. Ensure output follows naming conventions
4. Complete all validation steps
"""
        
        return final_prompt
    
    def _determine_phase_position(self, phase_config: Dict[str, Any]) -> str:
        """Determine if this is first, middle, or last phase."""
        has_previous = phase_config.get('depends_on') is not None
        has_next = phase_config.get('next_phase') is not None
        
        if not has_previous and has_next:
            return "first"
        elif has_previous and has_next:
            return "middle"
        elif has_previous and not has_next:
            return "last"
        else:
            return "single"  # Only one phase
    
    def _select_mechanics_sections(self, phase_position: str) -> str:
        """Select the appropriate mechanics sections based on phase position."""
        content = self.mechanics_content
        
        # Always include universal mechanics
        sections = []
        
        # Extract universal mechanics
        universal_match = re.search(
            r'## 🔄 UNIVERSAL MECHANICS \(ALL PHASES\)(.*?)(?=## 🎯 PHASE-SPECIFIC MECHANICS)',
            content,
            re.DOTALL
        )
        if universal_match:
            sections.append("## 🔄 UNIVERSAL MECHANICS (ALL PHASES)" + universal_match.group(1))
        
        # Extract file lifecycle validation
        lifecycle_match = re.search(
            r'## 🔍 FILE LIFECYCLE VALIDATION(.*?)(?=## 🛡️ ERROR RECOVERY PROCEDURES)',
            content,
            re.DOTALL
        )
        if lifecycle_match:
            sections.append("## 🔍 FILE LIFECYCLE VALIDATION" + lifecycle_match.group(1))
        
        # Extract error recovery procedures
        error_match = re.search(
            r'## 🛡️ ERROR RECOVERY PROCEDURES(.*?)(?=## 📊 PROGRESS REPORTING)',
            content,
            re.DOTALL
        )
        if error_match:
            sections.append("## 🛡️ ERROR RECOVERY PROCEDURES" + error_match.group(1))
        
        # Extract phase-specific mechanics based on position
        if phase_position == "first":
            phase_match = re.search(
                r'### FIRST PHASE MECHANICS(.*?)(?=### MIDDLE PHASE MECHANICS)',
                content,
                re.DOTALL
            )
        elif phase_position == "middle":
            phase_match = re.search(
                r'### MIDDLE PHASE MECHANICS(.*?)(?=### LAST PHASE MECHANICS)',
                content,
                re.DOTALL
            )
        elif phase_position == "last":
            phase_match = re.search(
                r'### LAST PHASE MECHANICS(.*?)(?=## 🔍 FILE LIFECYCLE VALIDATION)',
                content,
                re.DOTALL
            )
        else:
            phase_match = None
        
        if phase_match:
            sections.append(f"### {phase_position.upper()} PHASE MECHANICS" + phase_match.group(1))
        
        return "\n\n".join(sections)
    
    def _substitute_variables(self, content: str, variables: Dict[str, str]) -> str:
        """Substitute all variables in the content."""
        result = content
        
        # Substitute all [[VARIABLE]] patterns
        for var_name, var_value in variables.items():
            pattern = f"\\[\\[{var_name}\\]\\]"
            result = re.sub(pattern, str(var_value), result)
        
        return result


def example_usage():
    """Example of how the workflow mechanics engine would be used."""
    
    # Example phase configuration
    phase_config = {
        "phase": "implement",
        "folder": "03-implement",
        "depends_on": "02-tasks",
        "next_phase": "04-test"
    }
    
    # Example workflow variables
    workflow_vars = {
        "ISSUE_NUMBER": "7",
        "ISSUE_TITLE": "Add health check endpoint",
        "PHASE_NAME": "Implementation",
        "CURRENT_PHASE_FOLDER": "03-implement",
        "PREVIOUS_PHASE_FOLDER": "02-tasks",
        "NEXT_LABEL": "implementation-complete",
        "OUTPUT_FILE": "issue-7-implementation-summary.md",
        "INPUT_FILE": "issue-7-task-breakdown.md",
        "SPECS_FOLDER": "specs",
        "IS_FIRST_PHASE": "false",
        "IS_MIDDLE_PHASE": "true",
        "IS_LAST_PHASE": "false",
        "PROGRESS_EMOJI": "⚙️",
        "PHASE_DESCRIPTION": "Implementing the health check endpoint based on task breakdown",
        "WORKFLOW_NAME": "Health Check Implementation",
        "COMPLETED_ITEM": "Task analysis reviewed",
        "CURRENT_ITEM": "Implementing endpoint logic",
        "PENDING_ITEM": "Writing tests and documentation",
        "COMPLETION_SUMMARY": "Health check endpoint implemented successfully",
        "DELIVERABLES_LIST": "- Health check endpoint code\\n- Unit tests\\n- Integration tests",
        "NEXT_ACTIONS": "Proceed to testing phase"
    }
    
    # Example agent business logic (pure, no workflow mechanics)
    agent_business_logic = """
# Implementation Agent

You are a Go backend developer implementing features based on task breakdowns.

## Your Role
- Implement the features described in the task breakdown
- Write clean, testable Go code
- Follow Go best practices and conventions
- Create comprehensive tests

## Implementation Process
1. Review the task breakdown from the previous phase
2. Implement each task systematically
3. Write unit tests for all new code
4. Write integration tests where appropriate
5. Document any implementation decisions

## Output Requirements
- Create implementation summary with code changes
- Include test coverage information
- Document any deviations from original plan
- Provide clear next steps for testing phase

## Quality Standards
- All code must be properly formatted (gofmt)
- All code must pass linting (golangci-lint)
- Minimum 80% test coverage
- All tests must pass
"""
    
    # Initialize the engine
    mechanics_file = Path("workflow-mechanics.md")
    if not mechanics_file.exists():
        print("❌ workflow-mechanics.md not found. Please ensure the file exists.")
        return
    
    engine = WorkflowMechanicsEngine(mechanics_file)
    
    # Compose the final prompt
    final_prompt = engine.compose_prompt(
        agent_business_logic=agent_business_logic,
        phase_config=phase_config,
        workflow_vars=workflow_vars
    )
    
    # Print the result (truncated for readability)
    print("=== COMPOSED PROMPT (FIRST 2000 CHARS) ===")
    print(final_prompt[:2000])
    print("\n... [TRUNCATED] ...")
    print(f"\nTotal prompt length: {len(final_prompt)} characters")
    
    # Show variable substitution example
    print("\n=== VARIABLE SUBSTITUTION EXAMPLE ===")
    sample_text = "Processing issue [[ISSUE_NUMBER]] in phase [[PHASE_NAME]] (folder: [[CURRENT_PHASE_FOLDER]])"
    substituted = engine._substitute_variables(sample_text, workflow_vars)
    print(f"Before: {sample_text}")
    print(f"After:  {substituted}")


if __name__ == "__main__":
    example_usage()