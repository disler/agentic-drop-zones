# WORKFLOW MECHANICS - NON-NEGOTIABLE RULES

> **CRITICAL**: This file contains universal workflow mechanics that MUST be followed by ALL agents in ALL phases. These rules are NON-NEGOTIABLE and prevent conflicts, ensure consistency, and maintain system integrity.

## 🚨 MANDATORY HIERARCHICAL NAMING RULES 🚨

### UNIVERSAL NAMING CONVENTION
```
ALL FILES MUST FOLLOW: issue-{number}-{hierarchical-pattern}.md
```

### HIERARCHICAL NAMING PATTERNS

#### BASE PATTERN
```
issue-{number}-{slug}.md
```

#### HIERARCHICAL PATTERN
```
issue-{number}-{splitkey}-{progressive-number}-{specific-slug}.md
```

### NAMING EXAMPLES

#### BASE FILES (Top-level documents)
```bash
✅ CORRECT BASE EXAMPLES:
issue-7-analysis.md
issue-7-implementation-summary.md
issue-7-test-strategy.md
issue-7-deployment-guide.md
issue-7-final-report.md
```

#### TASK SPLITTING (Alphabetical processing order)
```bash
✅ CORRECT TASK EXAMPLES:
issue-7-task-1-analyze-current-health-endpoint.md
issue-7-task-2-implement-simplified-format.md
issue-7-task-3-add-comprehensive-tests.md
issue-7-task-4-update-documentation.md
issue-7-task-5-deployment-validation.md
```

#### SUB-TASK SPLITTING (Progressive numbering)
```bash
✅ CORRECT SUB-TASK EXAMPLES:
issue-7-task-1-subtask-1-examine-existing-endpoint.md
issue-7-task-1-subtask-2-identify-response-format.md
issue-7-task-1-subtask-3-document-current-behavior.md
issue-7-task-2-subtask-1-design-new-format.md
issue-7-task-2-subtask-2-implement-changes.md
```

#### TEST SPLITTING (Progressive numbering)
```bash
✅ CORRECT TEST EXAMPLES:
issue-7-test-1-unit-tests.md
issue-7-test-2-integration-tests.md
issue-7-test-3-performance-tests.md
issue-7-test-4-security-tests.md
```

#### DOCUMENTATION SPLITTING (Progressive numbering)
```bash
✅ CORRECT DOCS EXAMPLES:
issue-7-docs-1-user-guide.md
issue-7-docs-2-api-documentation.md
issue-7-docs-3-deployment-guide.md
issue-7-docs-4-troubleshooting.md
```

### FORBIDDEN PATTERNS
```bash
❌ FORBIDDEN EXAMPLES (WILL CAUSE CONFLICTS):
task-1-analyze.md                           # Missing issue prefix
issue-7-task-analyze.md                     # Missing progressive number
issue-7-task-01-analyze.md                  # Zero-padding not required
issue-7-task_1_analyze.md                   # Underscores not allowed
issue-7-task-1-analyze_endpoint.md          # Mixed separators
implementation-summary.md                   # Missing issue number
test-strategy.md                           # Missing issue number
```

### PROGRESSIVE NUMBERING RULES

#### MANDATORY NUMBERING REQUIREMENTS
1. **SEQUENTIAL NUMBERING**: Use 1, 2, 3, 4, 5... (no zero-padding)
2. **NO GAPS**: Numbers must be consecutive (no skipping)
3. **ALPHABETICAL PROCESSING**: Files processed in alphabetical order by filename
4. **HIERARCHICAL CONSISTENCY**: Same pattern across all split types

#### SPLIT KEY DEFINITIONS
```bash
# MANDATORY: Use these exact split keys
TASK_SPLIT_KEY="task"           # For main task breakdown
SUBTASK_SPLIT_KEY="subtask"     # For sub-task breakdown
TEST_SPLIT_KEY="test"           # For test splitting
DOCS_SPLIT_KEY="docs"           # For documentation splitting
PHASE_SPLIT_KEY="phase"         # For phase splitting
STEP_SPLIT_KEY="step"           # For step-by-step processes
```

### HIERARCHICAL VALIDATION
```bash
# MANDATORY: Validate hierarchical file names before creation
validate_hierarchical_filename() {
    local filename="$1"
    
    # Base pattern validation
    local base_pattern="^issue-[0-9]+-[a-z0-9-]+\.md$"
    
    # Hierarchical pattern validation
    local hierarchical_pattern="^issue-[0-9]+-(task|subtask|test|docs|phase|step)-[0-9]+(-[a-z0-9-]+)*\.md$"
    
    if [[ "$filename" =~ $base_pattern ]] || [[ "$filename" =~ $hierarchical_pattern ]]; then
        echo "✅ Valid filename: $filename"
        return 0
    else
        echo "❌ ERROR: File name '$filename' violates hierarchical naming convention"
        echo "❌ REQUIRED PATTERNS:"
        echo "   Base: issue-{number}-{slug}.md"
        echo "   Hierarchical: issue-{number}-{splitkey}-{number}-{slug}.md"
        echo "❌ VALID SPLIT KEYS: task, subtask, test, docs, phase, step"
        return 1
    fi
}

# MANDATORY: Validate progressive numbering
validate_progressive_numbering() {
    local directory="$1"
    local split_key="$2"
    local issue_number="$3"
    
    # Find all files with the same split key
    local files=($(find "$directory" -name "issue-${issue_number}-${split_key}-*.md" | sort))
    
    if [ ${#files[@]} -eq 0 ]; then
        echo "✅ No existing files for split key: $split_key"
        return 0
    fi
    
    # Extract numbers and validate sequence
    local expected=1
    for file in "${files[@]}"; do
        local basename=$(basename "$file")
        local number=$(echo "$basename" | sed -n "s/issue-${issue_number}-${split_key}-\([0-9]\+\)-.*/\1/p")
        
        if [ "$number" != "$expected" ]; then
            echo "❌ ERROR: Progressive numbering violation"
            echo "❌ Expected: issue-${issue_number}-${split_key}-${expected}-..."
            echo "❌ Found: $basename"
            return 1
        fi
        
        ((expected++))
    done
    
    echo "✅ Progressive numbering validated for $split_key (1-$((expected-1)))"
    return 0
}

# MANDATORY: Call validation before file creation
FILENAME_VALIDATION_RESULT=$(validate_hierarchical_filename "$OUTPUT_FILE")
if [ $? -ne 0 ]; then
    handle_error "$FILENAME_VALIDATION_RESULT" 1
fi
```

## 📋 ALPHABETICAL PROCESSING ORDER

### PROCESSING ORDER RULES
```bash
# MANDATORY: Files are processed in strict alphabetical order by filename
# This ensures predictable execution sequence for hierarchical workflows

# Example processing order:
# 1. issue-7-task-1-analyze-current-health-endpoint.md
# 2. issue-7-task-2-implement-simplified-format.md  
# 3. issue-7-task-3-add-comprehensive-tests.md
# 4. issue-7-task-4-update-documentation.md
# 5. issue-7-task-5-deployment-validation.md
```

### ALPHABETICAL PROCESSING IMPLEMENTATION
```bash
# MANDATORY: Process files in alphabetical order
process_files_alphabetically() {
    local directory="$1"
    local pattern="$2"
    
    # Find and sort files alphabetically
    local files=($(find "$directory" -name "$pattern" | sort))
    
    if [ ${#files[@]} -eq 0 ]; then
        echo "⚠️  No files found matching pattern: $pattern"
        return 0
    fi
    
    echo "📋 Processing ${#files[@]} files in alphabetical order:"
    
    local index=1
    for file in "${files[@]}"; do
        local filename=$(basename "$file")
        echo "  $index. $filename"
        
        # Process file here (agent-specific logic)
        process_single_file "$file"
        
        if [ $? -ne 0 ]; then
            handle_error "Failed to process file: $filename" 1
        fi
        
        ((index++))
    done
    
    echo "✅ All files processed successfully in alphabetical order"
}
```

### FILE MATCHING PATTERNS
```bash
# MANDATORY: Use these patterns for file matching and processing

# Match all files for an issue
ISSUE_PATTERN="issue-[[ISSUE_NUMBER]]-*.md"

# Match specific split types
TASK_PATTERN="issue-[[ISSUE_NUMBER]]-task-*.md"
SUBTASK_PATTERN="issue-[[ISSUE_NUMBER]]-task-*-subtask-*.md"
TEST_PATTERN="issue-[[ISSUE_NUMBER]]-test-*.md"
DOCS_PATTERN="issue-[[ISSUE_NUMBER]]-docs-*.md"
PHASE_PATTERN="issue-[[ISSUE_NUMBER]]-phase-*.md"
STEP_PATTERN="issue-[[ISSUE_NUMBER]]-step-*.md"

# Match specific task and its subtasks
TASK_AND_SUBTASKS_PATTERN="issue-[[ISSUE_NUMBER]]-task-[[TASK_NUMBER]]-*.md"

# Match base files only (no hierarchical splitting)
BASE_PATTERN="issue-[[ISSUE_NUMBER]]-[^-]*\.md"
```

### PARTIAL STRING MATCHING
```bash
# MANDATORY: Support partial string matching for flexible file operations

# Find files by partial slug matching
find_files_by_slug() {
    local directory="$1"
    local issue_number="$2"
    local partial_slug="$3"
    
    # Use grep for partial matching within filenames
    find "$directory" -name "issue-${issue_number}-*.md" | grep "$partial_slug" | sort
}

# Find files by split key and number range
find_files_by_range() {
    local directory="$1"
    local issue_number="$2"
    local split_key="$3"
    local start_num="$4"
    local end_num="$5"
    
    local files=()
    for ((i=start_num; i<=end_num; i++)); do
        local pattern="issue-${issue_number}-${split_key}-${i}-*.md"
        local found=($(find "$directory" -name "$pattern"))
        files+=("${found[@]}")
    done
    
    # Sort and return
    printf '%s\n' "${files[@]}" | sort
}

# Find next available number for split key
get_next_number() {
    local directory="$1"
    local issue_number="$2"
    local split_key="$3"
    
    # Find highest existing number
    local highest=0
    local files=($(find "$directory" -name "issue-${issue_number}-${split_key}-*.md"))
    
    for file in "${files[@]}"; do
        local basename=$(basename "$file")
        local number=$(echo "$basename" | sed -n "s/issue-${issue_number}-${split_key}-\([0-9]\+\)-.*/\1/p")
        
        if [ "$number" -gt "$highest" ]; then
            highest="$number"
        fi
    done
    
    echo $((highest + 1))
}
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

## 🔄 HIERARCHICAL WORKFLOW MECHANICS

### TASK SPLITTING WORKFLOW
```bash
# MANDATORY: Handle task splitting with progressive numbering
handle_task_splitting() {
    local source_file="$1"
    local target_directory="$2"
    local issue_number="$3"
    
    echo "🔄 Initiating task splitting workflow"
    
    # Validate source file exists
    if [ ! -f "$source_file" ]; then
        handle_error "Source file not found: $source_file" 1
    fi
    
    # Extract task requirements from source file
    # (Agent-specific logic to parse and split tasks)
    
    # Get next available task numbers
    local next_task_num=$(get_next_number "$target_directory" "$issue_number" "task")
    
    echo "✅ Next task number: $next_task_num"
    echo "📋 Creating task files in alphabetical processing order"
    
    # Create task files with progressive numbering
    # (This would be populated by agent-specific logic)
    
    echo "✅ Task splitting completed"
}
```

### SUB-TASK SPLITTING WORKFLOW
```bash
# MANDATORY: Handle sub-task splitting within existing tasks
handle_subtask_splitting() {
    local parent_task_file="$1"
    local target_directory="$2"
    local issue_number="$3"
    
    echo "🔄 Initiating sub-task splitting workflow"
    
    # Extract parent task number from filename
    local parent_task_num=$(echo "$(basename "$parent_task_file")" | sed -n 's/issue-[0-9]\+-task-\([0-9]\+\)-.*/\1/p')
    
    if [ -z "$parent_task_num" ]; then
        handle_error "Cannot extract parent task number from: $parent_task_file" 1
    fi
    
    # Get next available subtask number for this parent task
    local next_subtask_num=$(get_next_number "$target_directory" "$issue_number" "task-${parent_task_num}-subtask")
    
    echo "✅ Parent task: $parent_task_num"
    echo "✅ Next subtask number: $next_subtask_num"
    
    # Create subtask files with hierarchical naming
    # (Agent-specific logic would populate this)
    
    echo "✅ Sub-task splitting completed"
}
```

### HIERARCHICAL FILE MOVEMENT
```bash
# MANDATORY: Move files while preserving hierarchical relationships
move_hierarchical_files() {
    local source_directory="$1"
    local target_directory="$2"
    local issue_number="$3"
    local pattern="$4"
    
    echo "🔄 Moving hierarchical files: $pattern"
    
    # Find files matching pattern in alphabetical order
    local files=($(find "$source_directory" -name "$pattern" | sort))
    
    if [ ${#files[@]} -eq 0 ]; then
        echo "⚠️  No files found matching pattern: $pattern"
        return 0
    fi
    
    # Create target directory if needed
    mkdir -p "$target_directory"
    
    # Move files in alphabetical order
    for file in "${files[@]}"; do
        local filename=$(basename "$file")
        local target_path="$target_directory/$filename"
        
        if mv "$file" "$target_path"; then
            echo "✅ Moved: $filename"
        else
            handle_error "Failed to move file: $filename" 1
        fi
    done
    
    echo "✅ Hierarchical file movement completed"
}
```

### HIERARCHICAL VALIDATION
```bash
# MANDATORY: Validate hierarchical file structure integrity
validate_hierarchical_structure() {
    local directory="$1"
    local issue_number="$2"
    
    echo "🔍 Validating hierarchical structure for issue $issue_number"
    
    # Validate task numbering sequence
    local task_validation=$(validate_progressive_numbering "$directory" "task" "$issue_number")
    if [ $? -ne 0 ]; then
        handle_error "Task numbering validation failed: $task_validation" 1
    fi
    
    # Validate subtask numbering for each task
    local task_files=($(find "$directory" -name "issue-${issue_number}-task-*.md" | grep -v subtask | sort))
    
    for task_file in "${task_files[@]}"; do
        local task_num=$(echo "$(basename "$task_file")" | sed -n 's/issue-[0-9]\+-task-\([0-9]\+\)-.*/\1/p')
        
        if [ -n "$task_num" ]; then
            local subtask_validation=$(validate_progressive_numbering "$directory" "task-${task_num}-subtask" "$issue_number")
            if [ $? -ne 0 ]; then
                handle_error "Subtask numbering validation failed for task $task_num: $subtask_validation" 1
            fi
        fi
    done
    
    # Validate other split types
    for split_key in "test" "docs" "phase" "step"; do
        local split_validation=$(validate_progressive_numbering "$directory" "$split_key" "$issue_number")
        if [ $? -ne 0 ]; then
            echo "⚠️  Warning: $split_key numbering issues: $split_validation"
        fi
    done
    
    echo "✅ Hierarchical structure validation completed"
}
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
    
    # Validate file follows hierarchical naming convention
    local filename=$(basename "$output_path")
    local validation_result=$(validate_hierarchical_filename "$filename")
    if [ $? -ne 0 ]; then
        handle_error "Output file violates hierarchical naming convention: $validation_result" 1
    fi
    
    # Validate progressive numbering if applicable
    if [[ "$filename" =~ issue-[0-9]+-(task|subtask|test|docs|phase|step)-[0-9]+ ]]; then
        local issue_num=$(echo "$filename" | sed -n 's/issue-\([0-9]\+\)-.*/\1/p')
        local split_key=$(echo "$filename" | sed -n 's/issue-[0-9]\+-\([a-z]\+\)-.*/\1/p')
        local directory=$(dirname "$output_path")
        
        local numbering_result=$(validate_progressive_numbering "$directory" "$split_key" "$issue_num")
        if [ $? -ne 0 ]; then
            handle_error "Progressive numbering validation failed: $numbering_result" 1
        fi
    fi
    
    echo "✅ Output file validation successful: $output_path"
    echo "✅ Hierarchical naming and progressive numbering validated"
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

### HIERARCHICAL VARIABLES
```bash
# These variables support hierarchical naming and processing:
# [[SPLIT_KEY]]              - Type of split (task, subtask, test, docs, phase, step)
# [[PROGRESSIVE_NUMBER]]     - Sequential number for split (1, 2, 3...)
# [[PARENT_TASK_NUMBER]]     - Parent task number for subtasks
# [[TASK_NUMBER]]            - Specific task number for task-related operations
# [[PROCESSING_ORDER]]       - Alphabetical processing order indicator
# [[HIERARCHICAL_PATTERN]]   - Full hierarchical pattern for file matching
# [[NEXT_SPLIT_NUMBER]]      - Next available number for split type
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

## 📚 HIERARCHICAL WORKFLOW EXAMPLES

### COMPLETE WORKFLOW EXAMPLE
```bash
# Starting with base analysis file
issue-7-analysis.md

# Agent determines tasks need to be split
# Creates task files with progressive numbering:
issue-7-task-1-analyze-current-health-endpoint.md
issue-7-task-2-implement-simplified-format.md
issue-7-task-3-add-comprehensive-tests.md
issue-7-task-4-update-documentation.md
issue-7-task-5-deployment-validation.md

# Task 1 requires sub-task splitting:
issue-7-task-1-subtask-1-examine-existing-endpoint.md
issue-7-task-1-subtask-2-identify-response-format.md
issue-7-task-1-subtask-3-document-current-behavior.md

# Task 3 requires test splitting:
issue-7-task-3-test-1-unit-tests.md
issue-7-task-3-test-2-integration-tests.md
issue-7-task-3-test-3-performance-tests.md

# Task 4 requires documentation splitting:
issue-7-task-4-docs-1-user-guide.md
issue-7-task-4-docs-2-api-documentation.md
issue-7-task-4-docs-3-deployment-guide.md

# Final summary file
issue-7-implementation-summary.md
```

### ALPHABETICAL PROCESSING ORDER
```bash
# Files are processed in this exact order:
1. issue-7-analysis.md
2. issue-7-implementation-summary.md
3. issue-7-task-1-analyze-current-health-endpoint.md
4. issue-7-task-1-subtask-1-examine-existing-endpoint.md
5. issue-7-task-1-subtask-2-identify-response-format.md
6. issue-7-task-1-subtask-3-document-current-behavior.md
7. issue-7-task-2-implement-simplified-format.md
8. issue-7-task-3-add-comprehensive-tests.md
9. issue-7-task-3-test-1-unit-tests.md
10. issue-7-task-3-test-2-integration-tests.md
11. issue-7-task-3-test-3-performance-tests.md
12. issue-7-task-4-docs-1-user-guide.md
13. issue-7-task-4-docs-2-api-documentation.md
14. issue-7-task-4-docs-3-deployment-guide.md
15. issue-7-task-4-update-documentation.md
16. issue-7-task-5-deployment-validation.md
```

### FILE MATCHING EXAMPLES
```bash
# Find all files for issue 7
find . -name "issue-7-*.md" | sort

# Find all task files for issue 7
find . -name "issue-7-task-*.md" | sort

# Find all subtasks for task 1 of issue 7
find . -name "issue-7-task-1-subtask-*.md" | sort

# Find all test files for issue 7
find . -name "issue-7-test-*.md" | sort

# Find all documentation files for issue 7
find . -name "issue-7-docs-*.md" | sort

# Find files by partial slug matching
find . -name "issue-7-*.md" | grep "health" | sort

# Find task range (tasks 2-4)
for i in {2..4}; do find . -name "issue-7-task-${i}-*.md"; done | sort
```

### PROGRESSIVE NUMBERING VALIDATION EXAMPLE
```bash
# Validate task numbering for issue 7
validate_progressive_numbering "/specs" "task" "7"

# Expected output:
# ✅ Progressive numbering validated for task (1-5)

# Validate subtask numbering for task 1
validate_progressive_numbering "/specs" "task-1-subtask" "7"

# Expected output:
# ✅ Progressive numbering validated for task-1-subtask (1-3)
```

### HIERARCHICAL SPLITTING WORKFLOW
```bash
# 1. Start with base file
echo "Creating base analysis file..."
OUTPUT_FILE="issue-7-analysis.md"

# 2. Agent determines splitting is needed
echo "Agent analysis indicates task splitting required..."

# 3. Create task files with progressive numbering
for i in {1..5}; do
    TASK_FILE="issue-7-task-${i}-${TASK_SLUGS[$i]}.md"
    echo "Creating: $TASK_FILE"
done

# 4. Process files in alphabetical order
process_files_alphabetically "/specs" "issue-7-*.md"

# 5. Validate hierarchical structure
validate_hierarchical_structure "/specs" "7"
```

---

## 📋 IMPLEMENTATION CHECKLIST

### For Workflow System Developers:
- [ ] All variables are properly substituted before agent execution
- [ ] Phase position is correctly detected (first/middle/last)
- [ ] Error handling procedures are implemented
- [ ] GitHub API integration is working
- [ ] Hierarchical file naming validation is enforced
- [ ] Progressive numbering validation is implemented
- [ ] Alphabetical processing order is maintained
- [ ] Directory structure is maintained
- [ ] File matching patterns support hierarchical structure
- [ ] Split key validation is enforced

### For Agent Developers:
- [ ] Agent business logic is separated from workflow mechanics
- [ ] No file system operations in agent code
- [ ] No GitHub API calls in agent code
- [ ] Agent focuses only on domain-specific tasks
- [ ] Output follows hierarchical naming conventions
- [ ] Progressive numbering is used for split files
- [ ] Split keys are used correctly (task, subtask, test, docs, phase, step)
- [ ] Alphabetical processing order is considered in file creation

### For System Administrators:
- [ ] GitHub CLI is installed and authenticated
- [ ] Required permissions are granted for issue management
- [ ] Specs folder structure is properly configured
- [ ] Error monitoring and alerting is in place
- [ ] Backup and recovery procedures are documented
- [ ] Hierarchical file structure monitoring is in place
- [ ] Progressive numbering integrity checks are automated

---

**🔒 ENFORCEMENT NOTICE**: These hierarchical workflow mechanics are NON-NEGOTIABLE and MUST be followed by all agents in all phases. The hierarchical naming strategy with progressive numbering and alphabetical processing order is MANDATORY for system integrity. Violations will result in workflow failures, processing order conflicts, and system inconsistencies. 

**CRITICAL REQUIREMENTS**:
- ✅ ALL files MUST use hierarchical naming patterns
- ✅ Progressive numbering MUST be sequential (1, 2, 3...)
- ✅ Alphabetical processing order MUST be maintained
- ✅ Split keys MUST be validated (task, subtask, test, docs, phase, step)
- ✅ File matching patterns MUST support hierarchical structure

Any modifications to these mechanics must be approved through the proper change management process.