---
name: Implement Tasks
tools:
  bash: true
  read: true
  write: true
  list: true
description: Implement tasks sequentially and update GitHub progress
---

# Implement Tasks

This command implements tasks sequentially, one at a time, using the analysis and task specifications as input.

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
  gh issue comment ISSUE_NUMBER --body "⚙️ **Implementation Started**

  Beginning sequential task implementation based on the task breakdown.

  **Progress:**
  - ✅ Task specifications loaded
  - 🔄 Setting up implementation environment
  - ⏳ Processing tasks in order
  - ⏳ Updating GitHub checklist as tasks complete

  Tasks will be implemented one by one with progress updates."
  ```

### 2. Copy Files from Previous Phase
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
  for file in "[[OUTPUT_FILE]]" issue-[[ISSUE_NUMBER]]-task-*.md; do
      if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/$file" ]; then
          echo "❌ ERROR: Required file $file not found"
          exit 1
      fi
  done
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
- Move all task files with error handling:
  ```bash
  for task_file in [[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-task-*.md; do
      if [ -f "$task_file" ]; then
          if mv "$task_file" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
              echo "✅ Successfully moved $(basename "$task_file")"
          else
              echo "❌ ERROR: Failed to move $(basename "$task_file")"
              exit 1
          fi
      fi
  done
  ```
- Clean up empty previous phase directory:
  ```bash
  if [ -z "$(ls -A "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]")" ]; then
      rmdir "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]"
      echo "✅ Cleaned up empty previous phase directory"
  fi
  ```

### 3. Verify Dependencies
- Verify all required files exist in current phase folder
- Read the task summary to understand the implementation plan
- Identify the total number of tasks to process
- Validate that tasks are numbered sequentially

**Note**: The dependency validation is now configurable through the workflow validation settings. The system will automatically check for:
- Required task specification files (issue-{ISSUE_NUMBER}-task-*.md)
- Task checklist patterns in GitHub issue comments
- File-based dependencies from previous phases
- Content-based validation as configured in drops-gh.yaml

### 4. Create Feature Branch
Before starting implementation, create a feature branch:
```bash
# Create and checkout feature branch
BRANCH_NAME="feature/issue-ISSUE_NUMBER-$(echo 'ISSUE_TITLE' | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/--*/-/g' | sed 's/^-\|-$//g')"
git checkout -b "$BRANCH_NAME"

# Post comment about branch creation
gh issue comment ISSUE_NUMBER --body "🌿 **Feature Branch Created**

Created feature branch: \`$BRANCH_NAME\`

**Implementation Progress:**
- ✅ Feature branch created and checked out
- 🔄 Beginning task-by-task implementation
- ⏳ Will create commits for each completed task

All implementation work will be done on this branch and submitted as a pull request when complete."
```

### 5. Sequential Task Implementation
Process tasks in numerical order (task-1, task-2, task-3, etc.):

For each task:

#### 5.1 Load Task Specification
- Read the task file: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-task-{N}-*.md`
- Review the task requirements and acceptance criteria
- Understand prerequisites and dependencies
- Check the definition of done

#### 5.2 Implement the Task
- **Analyze Requirements**: Review what needs to be built
- **Plan Implementation**: Determine files to create/modify
- **Write Code**: Implement the specific functionality
- **Follow Standards**: Use project coding standards and patterns
- **Handle Errors**: Include proper error handling and validation
- **Add Comments**: Document complex logic and decisions

#### 5.3 Create/Update Files
Based on the task requirements:
- Create new files as specified
- Modify existing files following the task specifications
- Update configuration files if needed
- Add or update database migrations if required
- Update dependencies in package files

#### 4.4 Validate Implementation
- Verify the code compiles/runs without errors
- Check that acceptance criteria are met
- Ensure integration with existing code works
- Validate that prerequisites for next tasks are satisfied

#### 4.5 Update GitHub Task Checklist
After completing each task, update the GitHub issue to check off the completed task:

```bash
# Get the current issue body
CURRENT_BODY=$(gh issue view ISSUE_NUMBER --json body -q .body)

# Update the task checkbox from [ ] to [x] for the completed task
UPDATED_BODY=$(echo "$CURRENT_BODY" | sed "s/- \[ \] \*\*Task {N}\*\*/- [x] **Task {N}**/")

# Update the issue with the new body
gh issue edit ISSUE_NUMBER --body "$UPDATED_BODY"

# Post a progress comment
gh issue comment ISSUE_NUMBER --body "✅ **Task {N} Completed**: {Task Title}

**Implementation Summary:**
- {Brief description of what was implemented}
- Files modified/created: {list key files}
- Acceptance criteria verified: ✅

**Next**: Proceeding to Task {N+1}"
```

### 5. Create Implementation Summary
After all tasks are completed, create a comprehensive summary file: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-implementation-summary.md`

Include:
- List of all completed tasks
- Files created and modified
- Key implementation decisions
- Integration points established
- Performance considerations
- Security measures implemented
- Known limitations or technical debt

### 6. Validate Complete Implementation
- Review all task completion criteria
- Verify integration between all implemented components
- Check that the overall feature works as specified in the original analysis
- Ensure code quality standards are met
- Validate that all acceptance criteria from the analysis are satisfied

### 7. Complete Progress Tracking
- Post final completion comment:
  ```bash
  gh issue comment ISSUE_NUMBER --body "🎉 **Implementation Complete**

  All {N} tasks have been successfully implemented!

  **Implementation Results:**
  - ✅ All {N} tasks completed and checked off
  - 📁 Implementation files: \`SPECS_FOLDER/CURRENT_PHASE_FOLDER/\`
  - 🔧 {X} files created/modified
  - 🎯 All acceptance criteria satisfied
  - 🔗 Components integrated and working

  **Key Deliverables:**
  - {List major components implemented}
  - {List key features working}
  - {List integration points established}

  **Next Steps:**
  1. Code is ready for testing phase
  2. All functionality implemented per specifications
  3. Ready for comprehensive test suite creation

  The issue is now ready for the testing phase."
  ```
- Remove "in-progress" label: `gh issue edit ISSUE_NUMBER --remove-label "in-progress"`
- The system will automatically transition to the next phase label

## Error Handling

If a task cannot be completed:
- Document the blocker in the task file
- Post a comment explaining the issue
- Add "blocked" label to the GitHub issue
- Stop processing until the blocker is resolved

## Output Format
Display a professional summary showing:
- Number of tasks completed
- Files created and modified
- GitHub issue checklist updated
- Implementation summary created
- Next phase preparation status