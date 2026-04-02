---
name: Create Tasks
tools:
  bash: true
  read: true
  write: true
  list: true
description: Decompose issue analysis into manageable, numbered tasks
---

# Create Tasks

This command takes the comprehensive issue analysis and decomposes it into manageable, numbered tasks that can be implemented sequentially.

## Variables

ISSUE_NUMBER: [[ISSUE_NUMBER]]
ISSUE_TITLE: [[ISSUE_TITLE]]
ISSUE_BODY: [[ISSUE_BODY]]
ISSUE_URL: [[ISSUE_URL]]
REPO_PATH: [[REPO_PATH]]
SPECS_FOLDER: [[SPECS_FOLDER]]
OUTPUT_FILE: [[OUTPUT_FILE]]
CURRENT_PHASE_FOLDER: [[CURRENT_PHASE_FOLDER]]
PREVIOUS_PHASE_FOLDER: [[PREVIOUS_PHASE_FOLDER]]

## Workflow

### 1. Start Progress Tracking
- Add "in-progress" label to the issue: `gh issue edit ISSUE_NUMBER --add-label "in-progress"`
- Post initial comment to the issue:
  ```bash
  gh issue comment ISSUE_NUMBER --body "🔧 **Task Decomposition Started**

  Breaking down the analysis into manageable implementation tasks.

  **Progress:**
  - ✅ Analysis review completed
  - 🔄 Creating numbered task breakdown
  - ⏳ Generating GitHub task checklist
  - ⏳ Preparing task specifications

  This will create a detailed task list for sequential implementation."
  ```

### 2. Copy Analysis from Previous Phase
- Navigate to the repository: `REPO_PATH`
- Validate phase folder structure:
  ```bash
  PHASE_DIR="[[CURRENT_PHASE_FOLDER]]"
  if [[ "$PHASE_DIR" == *"/"* ]]; then
      echo "❌ ERROR: Phase folder cannot contain slashes"
      exit 1
  fi
  mkdir -p "[[SPECS_FOLDER]]/$PHASE_DIR"
  ```
- Verify required files exist before moving:
  ```bash
  if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[OUTPUT_FILE]]" ]; then
      echo "❌ ERROR: Required analysis file not found"
      exit 1
  fi
  ```
- Move analysis file with robust error handling:
  ```bash
  if mv "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[OUTPUT_FILE]]" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
      echo "✅ Successfully moved analysis file"
      # Verify source no longer exists
      if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[OUTPUT_FILE]]" ]; then
          echo "✅ Source file properly removed"
      else
          echo "❌ ERROR: Source file still exists after move"
          exit 1
      fi
  else
      echo "❌ ERROR: Failed to move analysis file"
      exit 1
  fi
  ```
- Clean up empty previous phase directory:
  ```bash
  if [ -z "$(ls -A "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]")" ]; then
      rmdir "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]"
      echo "✅ Cleaned up empty previous phase directory"
  fi
  ```

### 3. Analysis Review
- Read the analysis file from: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/OUTPUT_FILE`
- Extract the implementation plan and acceptance criteria
- Identify all components that need to be built
- Understand dependencies between different parts
- Review technical requirements and constraints

### 4. Task Decomposition
Break down the implementation into numbered, sequential tasks following these principles:
- **Granular**: Each task should be completable in 1-4 hours
- **Sequential**: Tasks should build upon each other logically
- **Testable**: Each task should have clear completion criteria
- **Independent**: Minimize dependencies between tasks where possible
- **Ordered**: Number tasks in implementation order (task-1, task-2, etc.)

### 5. Create Individual Task Files
For each identified task, create a separate markdown file: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-task-{task_number}-{task_title_slug}.md`

Each task file should contain:

```markdown
# Task {task_number}: {Task Title}

## Overview
Brief description of what this task accomplishes.

## Prerequisites
- List any previous tasks that must be completed first
- Required knowledge or setup

## Implementation Details
### What to Build
- Specific components, functions, or features to implement
- File locations and naming conventions
- Code structure requirements

### Acceptance Criteria
- [ ] Specific, testable criteria for task completion
- [ ] Performance requirements if applicable
- [ ] Integration requirements

### Technical Specifications
- APIs to implement
- Database changes required
- Configuration updates needed
- Dependencies to add

## Testing Requirements
- Unit tests to write
- Integration tests needed
- Manual testing steps

## Definition of Done
- [ ] Code implemented and reviewed
- [ ] Tests written and passing
- [ ] Documentation updated
- [ ] Integration verified
- [ ] Ready for next task

## Notes
Any additional context, warnings, or considerations.
```

### 6. Create GitHub Issue Task List
Generate a comprehensive task checklist and post it to the GitHub issue. This checklist format is configured in the workflow validation settings and will be automatically detected by the implementation phase:

```bash
gh issue comment ISSUE_NUMBER --body "📋 **Implementation Task Breakdown**

Based on the analysis, here are the implementation tasks in order:

## Task Checklist
- [ ] **Task 1**: {Task 1 Title}
  - {Brief description}
  - Estimated effort: {X hours}

- [ ] **Task 2**: {Task 2 Title}
  - {Brief description}
  - Estimated effort: {X hours}

- [ ] **Task 3**: {Task 3 Title}
  - {Brief description}
  - Estimated effort: {X hours}

[Continue for all tasks...]

## Implementation Notes
- Tasks should be completed in the order listed
- Each task builds upon the previous ones
- Detailed specifications are available in the specs folder
- Check off tasks as they are completed

**Total Estimated Effort**: {X hours}
**Number of Tasks**: {N}

The implementation phase will process these tasks sequentially."
```

**Note**: The task checklist format above follows the configured validation patterns:
- "Implementation Task Breakdown" header for detection
- "Task N:" format for numbered tasks
- "- [ ]" checkbox format for GitHub task tracking
- This format is automatically validated by the workflow system

### 7. Validate Task Creation
Validate that all tasks have been properly created:
- Verify all task files exist in the current phase folder
- Confirm task numbering is sequential and complete
- Validate that GitHub issue checklist was posted successfully
- Ensure task specifications meet quality standards

### 8. Complete Progress Tracking
- Post completion comment to the issue:
  ```bash
  gh issue comment ISSUE_NUMBER --body "✅ **Task Decomposition Complete**

  Successfully broke down the implementation into {N} manageable tasks.

  **Results:**
  - 📋 {N} numbered tasks created with detailed specifications
  - 📁 Task files: \`SPECS_FOLDER/CURRENT_PHASE_FOLDER/\`
  - 🎯 GitHub task checklist posted above
  - ⏱️ Total estimated effort: {X hours}
  - 🔗 Task dependencies mapped and documented

  **Next Steps:**
  1. Review the task breakdown and checklist
  2. Implementation phase will process tasks sequentially
  3. Each completed task will be checked off automatically

  The issue is now ready for the implementation phase."
  ```
- Remove "in-progress" label: `gh issue edit ISSUE_NUMBER --remove-label "in-progress"`
- The system will automatically transition to the next phase label

## Output Format
Display a professional summary showing:
- Number of tasks created
- Task file locations
- GitHub issue updated with task checklist
- Estimated total implementation effort
- Next phase preparation status