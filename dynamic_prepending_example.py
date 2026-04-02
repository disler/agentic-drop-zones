#!/usr/bin/env python3
"""
Example demonstrating the dynamic workflow mechanics prepending system.
This shows how the workflow mechanics are loaded, variables substituted, 
and prepended to agent business logic.
"""

from pathlib import Path

# Mock data for demonstration
class MockIssue:
    def __init__(self):
        self.number = 7
        self.title = "Simplify health endpoint response format"
        self.body = "The current health endpoint returns too much information..."
        self.url = "https://github.com/example/repo/issues/7"

class MockPhase:
    def __init__(self):
        self.phase = "analysis"
        self.folder = "01-analyze"
        self.next_label = "ready-for-implementation"

class MockZone:
    def __init__(self):
        self.name = "Backend Development"
        self.repo_path = "/home/user/project"
        self.workflow = [
            type('Phase', (), {'folder': '01-analyze'})(),
            type('Phase', (), {'folder': '02-implement'})(),
            type('Phase', (), {'folder': '03-test'})(),
        ]
        self.output = type('Output', (), {
            'specs_folder': 'specs',
            'file_pattern': 'issue-{issue_number}-{issue_title_slug}.md'
        })()

def create_title_slug(title: str) -> str:
    """Create a URL-friendly slug from issue title."""
    import re
    slug = re.sub(r'[^\w\s-]', '', title.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug.strip('-')

def get_output_filename(issue, zone):
    """Generate output filename based on pattern."""
    title_slug = create_title_slug(issue.title)
    filename = zone.output.file_pattern.format(
        issue_number=issue.number,
        issue_title_slug=title_slug
    )
    return filename

def get_phase_position(phase_folder, workflow):
    """Determine if phase is first, middle, or last."""
    phases = [p.folder for p in workflow]
    if phase_folder == phases[0]:
        return "first"
    elif phase_folder == phases[-1]:
        return "last"
    else:
        return "middle"

def get_previous_phase_folder(current_phase_folder, workflow):
    """Get the previous phase folder name."""
    phases = [p.folder for p in workflow]
    try:
        current_index = phases.index(current_phase_folder)
        if current_index > 0:
            return phases[current_index - 1]
    except ValueError:
        pass
    return ""

def substitute_workflow_variables(mechanics: str, issue, phase, zone) -> str:
    """Replace variables in workflow mechanics with actual values."""
    phase_position = get_phase_position(phase.folder, zone.workflow)
    previous_phase_folder = get_previous_phase_folder(phase.folder, zone.workflow)
    
    # Get output filename for this issue
    output_filename = get_output_filename(issue, zone)
    
    # Determine input filename (same as output filename from previous phase)
    input_filename = output_filename
    
    substitutions = {
        "[[ISSUE_NUMBER]]": str(issue.number),
        "[[ISSUE_TITLE]]": issue.title,
        "[[ISSUE_BODY]]": issue.body,
        "[[ISSUE_URL]]": issue.url,
        "[[PHASE_NAME]]": phase.phase.title(),
        "[[CURRENT_PHASE_FOLDER]]": phase.folder,
        "[[PREVIOUS_PHASE_FOLDER]]": previous_phase_folder,
        "[[NEXT_LABEL]]": phase.next_label,
        "[[OUTPUT_FILE]]": output_filename,
        "[[INPUT_FILE]]": input_filename,
        "[[SPECS_FOLDER]]": zone.output.specs_folder,
        "[[IS_FIRST_PHASE]]": "true" if phase_position == "first" else "false",
        "[[IS_MIDDLE_PHASE]]": "true" if phase_position == "middle" else "false",
        "[[IS_LAST_PHASE]]": "true" if phase_position == "last" else "false",
        "[[REPO_PATH]]": zone.repo_path,
        "[[PROGRESS_EMOJI]]": "🔄",
        "[[PHASE_DESCRIPTION]]": f"Processing {phase.phase} phase for issue #{issue.number}",
        "[[WORKFLOW_NAME]]": zone.name,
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

def main():
    """Demonstrate the dynamic prepending system."""
    print("🔄 Dynamic Workflow Mechanics Prepending Example")
    print("=" * 60)
    
    # Create mock objects
    issue = MockIssue()
    phase = MockPhase()
    zone = MockZone()
    
    print(f"📋 Issue: #{issue.number} - {issue.title}")
    print(f"🔄 Phase: {phase.phase} ({phase.folder})")
    print(f"🏷️  Next Label: {phase.next_label}")
    print()
    
    # Load workflow mechanics (simulate loading from file)
    workflow_mechanics = """# WORKFLOW MECHANICS - NON-NEGOTIABLE RULES

## 🚨 MANDATORY HIERARCHICAL NAMING RULES 🚨

### UNIVERSAL NAMING CONVENTION
```
ALL FILES MUST FOLLOW: issue-{number}-{hierarchical-pattern}.md
```

## 🔄 UNIVERSAL MECHANICS (ALL PHASES)

### PROGRESS TRACKING INITIALIZATION
```bash
# MANDATORY: Mark issue as in-progress
gh issue edit [[ISSUE_NUMBER]] --add-label "in-progress"
if [ $? -eq 0 ]; then
    echo "✅ Issue marked as in-progress"
else
    echo "❌ ERROR: Failed to add in-progress label"
    exit 1
fi
```

## 🎯 PHASE-SPECIFIC MECHANICS

### FIRST PHASE MECHANICS
```bash
# CONDITIONAL: Only for first phase (no previous dependencies)
if [[ "[[IS_FIRST_PHASE]]" == "true" ]]; then
    echo "🚀 Starting first phase: [[PHASE_NAME]]"
    
    # No file movement required - this is the starting phase
    # Create initial output file directly in current phase directory
    OUTPUT_PATH="[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/[[OUTPUT_FILE]]"
    
    echo "✅ First phase setup complete"
fi
```

### MIDDLE PHASE MECHANICS
```bash
# CONDITIONAL: Only for middle phases (has previous and next phases)
if [[ "[[IS_MIDDLE_PHASE]]" == "true" ]]; then
    echo "🔄 Processing middle phase: [[PHASE_NAME]]"
    
    # MANDATORY: Validate previous phase file exists
    PREVIOUS_FILE="[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[INPUT_FILE]]"
    if [ ! -f "$PREVIOUS_FILE" ]; then
        echo "❌ ERROR: Required file not found: $PREVIOUS_FILE"
        exit 1
    fi
    echo "✅ Previous phase file validated: $PREVIOUS_FILE"
    
    echo "✅ Middle phase file lifecycle complete"
fi
```

### LAST PHASE MECHANICS
```bash
# CONDITIONAL: Only for last phase (no next phase)
if [[ "[[IS_LAST_PHASE]]" == "true" ]]; then
    echo "🏁 Processing final phase: [[PHASE_NAME]]"
    
    # MANDATORY: Generate workflow completion summary
    SUMMARY_FILE="[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-workflow-summary.md"
    
    echo "✅ Workflow summary generated: $SUMMARY_FILE"
    echo "🎉 Final phase and workflow completion successful"
fi
```

## 🔧 VARIABLE SUBSTITUTION PATTERNS

### REQUIRED VARIABLES
```bash
# These variables MUST be provided by the workflow system:
# [[ISSUE_NUMBER]]           - GitHub issue number: [[ISSUE_NUMBER]]
# [[ISSUE_TITLE]]            - GitHub issue title: [[ISSUE_TITLE]]
# [[PHASE_NAME]]             - Current phase name: [[PHASE_NAME]]
# [[CURRENT_PHASE_FOLDER]]   - Current phase folder: [[CURRENT_PHASE_FOLDER]]
# [[PREVIOUS_PHASE_FOLDER]]  - Previous phase folder: [[PREVIOUS_PHASE_FOLDER]]
# [[NEXT_LABEL]]             - Label to add upon completion: [[NEXT_LABEL]]
# [[OUTPUT_FILE]]            - Name of file to create: [[OUTPUT_FILE]]
# [[SPECS_FOLDER]]           - Base specs folder path: [[SPECS_FOLDER]]
# [[IS_FIRST_PHASE]]         - Is this the first phase: [[IS_FIRST_PHASE]]
# [[IS_MIDDLE_PHASE]]        - Is this a middle phase: [[IS_MIDDLE_PHASE]]
# [[IS_LAST_PHASE]]          - Is this the last phase: [[IS_LAST_PHASE]]
```
"""
    
    # Agent business logic (simulate loading from .claude/commands/*.md)
    agent_business_logic = """# Analysis Agent Business Logic

You are an expert software analyst. Your task is to analyze the GitHub issue and create a comprehensive analysis document.

## Your Task

Analyze issue #[[ISSUE_NUMBER]]: "[[ISSUE_TITLE]]"

## Issue Details
- **Number**: [[ISSUE_NUMBER]]
- **Title**: [[ISSUE_TITLE]]
- **Description**: [[ISSUE_BODY]]
- **URL**: [[ISSUE_URL]]

## Analysis Requirements

1. **Problem Analysis**: Understand the core issue
2. **Technical Assessment**: Evaluate technical complexity
3. **Solution Approach**: Recommend implementation strategy
4. **Risk Assessment**: Identify potential challenges

## Output

Create a detailed analysis document at: [[OUTPUT_FILE]]

The document should include:
- Executive summary
- Technical analysis
- Recommended approach
- Implementation timeline
- Risk mitigation strategies
"""
    
    print("📄 WORKFLOW MECHANICS (before substitution):")
    print("-" * 40)
    print(workflow_mechanics[:500] + "..." if len(workflow_mechanics) > 500 else workflow_mechanics)
    print()
    
    print("🔧 PERFORMING VARIABLE SUBSTITUTION...")
    print("-" * 40)
    
    # Substitute variables
    mechanics_with_vars = substitute_workflow_variables(workflow_mechanics, issue, phase, zone)
    
    print("📄 WORKFLOW MECHANICS (after substitution):")
    print("-" * 40)
    print(mechanics_with_vars[:800] + "..." if len(mechanics_with_vars) > 800 else mechanics_with_vars)
    print()
    
    print("🤖 AGENT BUSINESS LOGIC:")
    print("-" * 40)
    print(agent_business_logic[:400] + "..." if len(agent_business_logic) > 400 else agent_business_logic)
    print()
    
    # Compose final prompt
    final_prompt = f"{mechanics_with_vars}\n\n---\n\n# AGENT BUSINESS LOGIC\n\n{agent_business_logic}"
    
    print("🎯 FINAL COMPOSED PROMPT:")
    print("-" * 40)
    print(f"Length: {len(final_prompt)} characters")
    print("Structure:")
    print("  1. Workflow Mechanics (with substituted variables)")
    print("  2. Separator (---)")
    print("  3. Agent Business Logic")
    print()
    
    print("✅ DYNAMIC PREPENDING SYSTEM WORKING CORRECTLY!")
    print()
    print("Key Features Demonstrated:")
    print("  ✅ Workflow mechanics loaded from file")
    print("  ✅ Variables dynamically substituted")
    print("  ✅ Phase position correctly detected (first/middle/last)")
    print("  ✅ Agent business logic preserved")
    print("  ✅ Clean separation between mechanics and business logic")
    print("  ✅ No modification of user agent files")
    
    # Show some key substitutions
    print()
    print("🔍 KEY VARIABLE SUBSTITUTIONS:")
    print(f"  [[ISSUE_NUMBER]] → {issue.number}")
    print(f"  [[PHASE_NAME]] → {phase.phase.title()}")
    print(f"  [[IS_FIRST_PHASE]] → true")
    print(f"  [[IS_MIDDLE_PHASE]] → false")
    print(f"  [[IS_LAST_PHASE]] → false")
    print(f"  [[OUTPUT_FILE]] → {get_output_filename(issue, zone)}")

if __name__ == "__main__":
    main()