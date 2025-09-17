# WORKFLOW MECHANICS - NON-NEGOTIABLE RULES

> **CRITICAL**: This file contains universal workflow mechanics that MUST be followed by ALL agents in ALL phases. These rules are NON-NEGOTIABLE and prevent conflicts, ensure consistency, and maintain system integrity.

## 🚨 MANDATORY FILE NAMING RULES 🚨

### UNIVERSAL NAMING CONVENTION
```
ALL FILES MUST FOLLOW: issue-[[ISSUE_NUMBER]]-{descriptive-name}.md
```

### NAMING EXAMPLES
```bash
✅ CORRECT EXAMPLES:
issue-7-implementation-summary.md
issue-7-test-strategy.md
issue-7-user-documentation.md
issue-7-task-1-analyze-current-health-endpoint.md
issue-7-task-2-implement-health-check-logic.md
issue-7-analysis-complete.md
issue-7-final-summary.md

❌ FORBIDDEN EXAMPLES (WILL CAUSE CONFLICTS):
implementation-summary.md          # Missing issue number
test-strategy.md                   # Missing issue number
user-documentation.md              # Missing issue number
task-1-analyze-endpoint.md         # Missing issue number
analysis.md                        # Generic name
summary.md                         # Generic name
```

### FILE NAMING VALIDATION
```bash
# MANDATORY: Validate file names before creation
FILENAME_PATTERN="^issue-[0-9]+-[a-z0-9-]+\.md$"
if [[ ! "$OUTPUT_FILE" =~ $FILENAME_PATTERN ]]; then
    echo "❌ ERROR: File name '$OUTPUT_FILE' violates naming convention"
    echo "❌ REQUIRED: issue-[[ISSUE_NUMBER]]-{descriptive-name}.md"
    exit 1
fi
```

## 📁 DIRECTORY STRUCTURE ENFORCEMENT

### FLAT DIRECTORY RULE
```bash
# MANDATORY: Enforce flat directory structure
if [[ "$PHASE_DIR" == *"/"* ]]; then
    echo "❌ ERROR: Phase folder cannot contain slashes: $PHASE_DIR"
    echo "❌ REQUIRED: Flat directory structure only"
    exit 1
fi
```

### DIRECTORY CREATION
```bash
# MANDATORY: Create phase directory if it doesn't exist
mkdir -p "[[SPECS_FOLDER]]/$PHASE_DIR"
if [ $? -ne 0 ]; then
    echo "❌ ERROR: Failed to create directory [[SPECS_FOLDER]]/$PHASE_DIR"
    exit 1
fi
echo "✅ Phase directory ready: [[SPECS_FOLDER]]/$PHASE_DIR"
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

### PROGRESS COMMENT TEMPLATE
```bash
# MANDATORY: Post standardized progress comment
gh issue comment [[ISSUE_NUMBER]] --body "[[PROGRESS_EMOJI]] **[[PHASE_NAME]] Started**

[[PHASE_DESCRIPTION]]

**Progress:**
- ✅ [[COMPLETED_ITEM]]
- 🔄 [[CURRENT_ITEM]]
- ⏳ [[PENDING_ITEM]]

**Status:** In Progress
**Phase:** [[PHASE_NAME]]
**Timestamp:** $(date -u '+%Y-%m-%d %H:%M:%S UTC')"

if [ $? -eq 0 ]; then
    echo "✅ Progress comment posted"
else
    echo "❌ ERROR: Failed to post progress comment"
    exit 1
fi
```

### ERROR HANDLING FRAMEWORK
```bash
# MANDATORY: Standardized error handling
handle_error() {
    local error_message="$1"
    local error_code="$2"
    
    echo "❌ ERROR: $error_message"
    
    # Post error to GitHub issue
    gh issue comment [[ISSUE_NUMBER]] --body "❌ **[[PHASE_NAME]] Error**

**Error:** $error_message
**Phase:** [[PHASE_NAME]]
**Timestamp:** $(date -u '+%Y-%m-%d %H:%M:%S UTC')

**Action Required:** Manual intervention needed to resolve this error."
    
    # Add blocked label
    gh issue edit [[ISSUE_NUMBER]] --add-label "blocked"
    gh issue edit [[ISSUE_NUMBER]] --remove-label "in-progress"
    
    exit ${error_code:-1}
}
```

### PROGRESS TRACKING COMPLETION
```bash
# MANDATORY: Remove in-progress label and add completion label
gh issue edit [[ISSUE_NUMBER]] --remove-label "in-progress"
gh issue edit [[ISSUE_NUMBER]] --add-label "[[NEXT_LABEL]]"

if [ $? -eq 0 ]; then
    echo "✅ Labels updated: removed 'in-progress', added '[[NEXT_LABEL]]'"
else
    echo "❌ ERROR: Failed to update labels"
    exit 1
fi
```

### COMPLETION COMMENT TEMPLATE
```bash
# MANDATORY: Post standardized completion comment
gh issue comment [[ISSUE_NUMBER]] --body "✅ **[[PHASE_NAME]] Complete**

[[COMPLETION_SUMMARY]]

**Deliverables:**
[[DELIVERABLES_LIST]]

**Next Steps:**
[[NEXT_ACTIONS]]

**Files Created:**
- \`[[OUTPUT_FILE]]\`

**Status:** Complete
**Phase:** [[PHASE_NAME]]
**Timestamp:** $(date -u '+%Y-%m-%d %H:%M:%S UTC')"

if [ $? -eq 0 ]; then
    echo "✅ Completion comment posted"
else
    echo "❌ ERROR: Failed to post completion comment"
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
        handle_error "Required file not found: $PREVIOUS_FILE" 1
    fi
    echo "✅ Previous phase file validated: $PREVIOUS_FILE"
    
    # MANDATORY: Move file from previous phase with validation
    if mv "$PREVIOUS_FILE" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
        echo "✅ Successfully moved file to current phase"
    else
        handle_error "Failed to move file from previous phase" 1
    fi
    
    # MANDATORY: Verify source file was removed
    if [ -f "$PREVIOUS_FILE" ]; then
        handle_error "Source file still exists after move operation" 1
    fi
    echo "✅ Source file properly removed"
    
    # MANDATORY: Clean up empty previous phase directory
    if [ -z "$(ls -A "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]")" ]; then
        rmdir "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]"
        echo "✅ Cleaned up empty previous phase directory"
    fi
    
    echo "✅ Middle phase file lifecycle complete"
fi
```

### LAST PHASE MECHANICS
```bash
# CONDITIONAL: Only for last phase (no next phase)
if [[ "[[IS_LAST_PHASE]]" == "true" ]]; then
    echo "🏁 Processing final phase: [[PHASE_NAME]]"
    
    # MANDATORY: Validate previous phase file exists
    PREVIOUS_FILE="[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[INPUT_FILE]]"
    if [ ! -f "$PREVIOUS_FILE" ]; then
        handle_error "Required file not found: $PREVIOUS_FILE" 1
    fi
    echo "✅ Previous phase file validated: $PREVIOUS_FILE"
    
    # MANDATORY: Move file from previous phase
    if mv "$PREVIOUS_FILE" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
        echo "✅ Successfully moved file to final phase"
    else
        handle_error "Failed to move file from previous phase" 1
    fi
    
    # MANDATORY: Clean up previous phase directory
    if [ -z "$(ls -A "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]")" ]; then
        rmdir "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]"
        echo "✅ Cleaned up previous phase directory"
    fi
    
    # MANDATORY: Generate workflow completion summary
    SUMMARY_FILE="[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-workflow-summary.md"
    cat > "$SUMMARY_FILE" << 'EOF'
# Workflow Summary - Issue [[ISSUE_NUMBER]]

## Overview
**Issue:** [[ISSUE_TITLE]]
**Workflow:** [[WORKFLOW_NAME]]
**Completion Date:** $(date -u '+%Y-%m-%d %H:%M:%S UTC')

## Phases Completed
[[PHASES_SUMMARY]]

## Final Deliverables
[[FINAL_DELIVERABLES]]

## Workflow Status
✅ **COMPLETE** - All phases successfully executed

## Next Actions
[[NEXT_ACTIONS]]
EOF
    
    echo "✅ Workflow summary generated: $SUMMARY_FILE"
    
    # MANDATORY: Mark workflow as complete
    gh issue edit [[ISSUE_NUMBER]] --add-label "workflow-complete"
    echo "✅ Workflow marked as complete"
    
    echo "🎉 Final phase and workflow completion successful"
fi
```

## 🔍 FILE LIFECYCLE VALIDATION

### PRE-OPERATION VALIDATION
```bash
# MANDATORY: Validate all required variables are set
validate_variables() {
    local required_vars=("ISSUE_NUMBER" "PHASE_NAME" "CURRENT_PHASE_FOLDER" "OUTPUT_FILE" "SPECS_FOLDER")
    
    for var in "${required_vars[@]}"; do
        if [ -z "${!var}" ]; then
            handle_error "Required variable not set: $var" 1
        fi
    done
    
    echo "✅ All required variables validated"
}

# MANDATORY: Call validation before any operations
validate_variables
```

### POST-OPERATION VALIDATION
```bash
# MANDATORY: Validate output file was created
validate_output() {
    local output_path="[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/[[OUTPUT_FILE]]"
    
    if [ ! -f "$output_path" ]; then
        handle_error "Output file was not created: $output_path" 1
    fi
    
    # Validate file is not empty
    if [ ! -s "$output_path" ]; then
        handle_error "Output file is empty: $output_path" 1
    fi
    
    # Validate file follows naming convention
    local filename=$(basename "$output_path")
    if [[ ! "$filename" =~ ^issue-[0-9]+-[a-z0-9-]+\.md$ ]]; then
        handle_error "Output file violates naming convention: $filename" 1
    fi
    
    echo "✅ Output file validation successful: $output_path"
}

# MANDATORY: Call validation after file creation
validate_output
```

## 🛡️ ERROR RECOVERY PROCEDURES

### ROLLBACK MECHANISM
```bash
# MANDATORY: Rollback procedure for failed operations
rollback_phase() {
    local rollback_reason="$1"
    
    echo "🔄 Initiating rollback: $rollback_reason"
    
    # Remove any partially created files
    if [ -f "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/[[OUTPUT_FILE]]" ]; then
        rm "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/[[OUTPUT_FILE]]"
        echo "✅ Removed partial output file"
    fi
    
    # Restore previous phase file if it was moved
    if [[ "[[IS_MIDDLE_PHASE]]" == "true" || "[[IS_LAST_PHASE]]" == "true" ]]; then
        local current_file="[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/[[INPUT_FILE]]"
        local previous_file="[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[INPUT_FILE]]"
        
        if [ -f "$current_file" ] && [ ! -f "$previous_file" ]; then
            mkdir -p "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]"
            mv "$current_file" "$previous_file"
            echo "✅ Restored previous phase file"
        fi
    fi
    
    # Update GitHub status
    gh issue edit [[ISSUE_NUMBER]] --remove-label "in-progress"
    gh issue edit [[ISSUE_NUMBER]] --add-label "blocked"
    
    gh issue comment [[ISSUE_NUMBER]] --body "🔄 **Phase Rollback Initiated**

**Reason:** $rollback_reason
**Phase:** [[PHASE_NAME]]
**Action:** Rollback completed, manual intervention required
**Timestamp:** $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
    
    echo "✅ Rollback completed"
}
```

### DEPENDENCY VALIDATION
```bash
# MANDATORY: Validate all dependencies before starting
validate_dependencies() {
    echo "🔍 Validating phase dependencies..."
    
    # Validate GitHub CLI is available
    if ! command -v gh &> /dev/null; then
        handle_error "GitHub CLI (gh) is not installed or not in PATH" 1
    fi
    
    # Validate GitHub authentication
    if ! gh auth status &> /dev/null; then
        handle_error "GitHub CLI is not authenticated" 1
    fi
    
    # Validate issue exists and is accessible
    if ! gh issue view [[ISSUE_NUMBER]] &> /dev/null; then
        handle_error "Cannot access GitHub issue [[ISSUE_NUMBER]]" 1
    fi
    
    # Validate specs folder exists
    if [ ! -d "[[SPECS_FOLDER]]" ]; then
        mkdir -p "[[SPECS_FOLDER]]"
        echo "✅ Created specs folder: [[SPECS_FOLDER]]"
    fi
    
    echo "✅ All dependencies validated"
}

# MANDATORY: Call dependency validation at start
validate_dependencies
```

## 📊 PROGRESS REPORTING

### STRUCTURED PROGRESS UPDATES
```bash
# MANDATORY: Post structured progress updates
update_progress() {
    local status="$1"
    local details="$2"
    local percentage="$3"
    
    gh issue comment [[ISSUE_NUMBER]] --body "📊 **Progress Update - [[PHASE_NAME]]**

**Status:** $status
**Progress:** $percentage%
**Details:** $details

**Current Phase:** [[PHASE_NAME]]
**Timestamp:** $(date -u '+%Y-%m-%d %H:%M:%S UTC')

---
*Automated progress update from workflow system*"
    
    echo "✅ Progress update posted: $status ($percentage%)"
}
```

### MILESTONE TRACKING
```bash
# MANDATORY: Track major milestones
track_milestone() {
    local milestone="$1"
    local description="$2"
    
    gh issue comment [[ISSUE_NUMBER]] --body "🎯 **Milestone Reached**

**Milestone:** $milestone
**Description:** $description
**Phase:** [[PHASE_NAME]]
**Timestamp:** $(date -u '+%Y-%m-%d %H:%M:%S UTC')

**Workflow Progress:**
[[WORKFLOW_PROGRESS_SUMMARY]]"
    
    echo "✅ Milestone tracked: $milestone"
}
```

## 🔧 VARIABLE SUBSTITUTION PATTERNS

### REQUIRED VARIABLES
```bash
# These variables MUST be provided by the workflow system:
# [[ISSUE_NUMBER]]           - GitHub issue number
# [[ISSUE_TITLE]]            - GitHub issue title
# [[PHASE_NAME]]             - Current phase name (e.g., "Analysis", "Implementation")
# [[CURRENT_PHASE_FOLDER]]   - Current phase folder name (e.g., "01-analyze")
# [[PREVIOUS_PHASE_FOLDER]]  - Previous phase folder name (e.g., "00-setup")
# [[NEXT_LABEL]]             - Label to add upon completion
# [[OUTPUT_FILE]]            - Name of file to create in current phase
# [[INPUT_FILE]]             - Name of file from previous phase (if applicable)
# [[SPECS_FOLDER]]           - Base specs folder path
# [[IS_FIRST_PHASE]]         - "true" if this is the first phase
# [[IS_MIDDLE_PHASE]]        - "true" if this is a middle phase
# [[IS_LAST_PHASE]]          - "true" if this is the last phase
# [[PROGRESS_EMOJI]]         - Emoji for progress updates
# [[PHASE_DESCRIPTION]]      - Description of what this phase does
# [[WORKFLOW_NAME]]          - Name of the overall workflow
```

### OPTIONAL VARIABLES
```bash
# These variables are optional and have defaults:
# [[COMPLETED_ITEM]]         - Default: "Phase initialization"
# [[CURRENT_ITEM]]           - Default: "Processing requirements"
# [[PENDING_ITEM]]           - Default: "Generating output"
# [[COMPLETION_SUMMARY]]     - Default: "Phase completed successfully"
# [[DELIVERABLES_LIST]]      - Default: "- Output file created"
# [[NEXT_ACTIONS]]           - Default: "Proceed to next phase"
```

## 🚀 EXECUTION FLOW

### MANDATORY EXECUTION ORDER
```bash
# 1. INITIALIZATION
validate_variables
validate_dependencies

# 2. PROGRESS TRACKING START
# (Universal mechanics - progress tracking initialization)

# 3. PHASE-SPECIFIC SETUP
# (Conditional mechanics based on phase position)

# 4. BUSINESS LOGIC EXECUTION
# (Agent-specific business logic goes here)

# 5. OUTPUT VALIDATION
validate_output

# 6. PROGRESS TRACKING END
# (Universal mechanics - progress tracking completion)

# 7. ERROR HANDLING (if needed)
# (Rollback procedures if any step fails)
```

---

## 📋 IMPLEMENTATION CHECKLIST

### For Workflow System Developers:
- [ ] All variables are properly substituted before agent execution
- [ ] Phase position is correctly detected (first/middle/last)
- [ ] Error handling procedures are implemented
- [ ] GitHub API integration is working
- [ ] File naming validation is enforced
- [ ] Directory structure is maintained

### For Agent Developers:
- [ ] Agent business logic is separated from workflow mechanics
- [ ] No file system operations in agent code
- [ ] No GitHub API calls in agent code
- [ ] Agent focuses only on domain-specific tasks
- [ ] Output follows required naming conventions

### For System Administrators:
- [ ] GitHub CLI is installed and authenticated
- [ ] Required permissions are granted for issue management
- [ ] Specs folder structure is properly configured
- [ ] Error monitoring and alerting is in place
- [ ] Backup and recovery procedures are documented

---

**🔒 ENFORCEMENT NOTICE**: These mechanics are NON-NEGOTIABLE and MUST be followed by all agents in all phases. Violations will result in workflow failures and system inconsistencies. Any modifications to these mechanics must be approved through the proper change management process.