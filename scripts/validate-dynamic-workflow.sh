#!/bin/bash

# Validation script for dynamic workflow system
# This script verifies that the emergency fixes have been properly applied

set -e

# Color definitions
RED='\033[31m'
GREEN='\033[32m'
YELLOW='\033[33m'
CYAN='\033[36m'
GRAY='\033[90m'
WHITE='\033[37m'
BOLD='\033[1m'
RESET='\033[0m'

print_status() {
    printf "${CYAN}ℹ️  %s${RESET}\n" "$1"
}

print_success() {
    printf "${GREEN}✅ %s${RESET}\n" "$1"
}

print_error() {
    printf "${RED}❌ %s${RESET}\n" "$1"
}

print_header() {
    printf "${BOLD}${CYAN}%s${RESET}\n" "$1"
}

print_section() {
    printf "${BOLD}${WHITE}%s${RESET}\n" "$1"
}

# Validation functions
validate_dynamic_variables() {
    print_section "Validating Dynamic Variables"
    
    local files=(
        ".claude/commands/create_tasks.md"
        ".claude/commands/implement_tasks.md"
        ".claude/commands/test_changes.md"
        ".claude/commands/document_changes.md"
    )
    
    local errors=0
    
    for file in "${files[@]}"; do
        if [[ -f "$file" ]]; then
            # Check for hard-coded phase folders
            if grep -q "CURRENT_PHASE_FOLDER: [0-9]" "$file"; then
                print_error "Hard-coded phase folder found in $file"
                errors=$((errors + 1))
            else
                print_success "Dynamic variables correct in $file"
            fi
        else
            print_error "File not found: $file"
            errors=$((errors + 1))
        fi
    done
    
    return $errors
}

validate_file_operations() {
    print_section "Validating File Operations"
    
    local files=(
        ".claude/commands/create_tasks.md"
        ".claude/commands/implement_tasks.md"
        ".claude/commands/test_changes.md"
        ".claude/commands/document_changes.md"
    )
    
    local errors=0
    
    for file in "${files[@]}"; do
        if [[ -f "$file" ]]; then
            # Check for cp operations (should be mv)
            if grep -q "cp \"SPECS_FOLDER/" "$file"; then
                print_error "Copy operation found in $file (should be move)"
                errors=$((errors + 1))
            else
                print_success "File operations correct in $file"
            fi
        fi
    done
    
    return $errors
}

validate_task_summary_removal() {
    print_section "Validating Task Summary Removal"
    
    local errors=0
    
    # Check command files for task-summary.md references
    if grep -r "task-summary.md" .claude/commands/; then
        print_error "task-summary.md references still exist in command files"
        errors=$((errors + 1))
    else
        print_success "task-summary.md references removed from command files"
    fi
    
    # Check drops-gh.yaml for task-summary.md requirement
    if grep -q "task-summary.md" "drops-gh.yaml"; then
        print_error "task-summary.md still required in drops-gh.yaml"
        errors=$((errors + 1))
    else
        print_success "task-summary.md requirement removed from drops-gh.yaml"
    fi
    
    return $errors
}

validate_workflow_configuration() {
    print_section "Validating Workflow Configuration"
    
    local errors=0
    
    # Check that drops-gh.yaml has proper dynamic structure
    if [[ -f "drops-gh.yaml" ]]; then
        # Verify workflow phases are properly configured
        if grep -q "folder:" "drops-gh.yaml" && grep -q "depends_on:" "drops-gh.yaml"; then
            print_success "Workflow configuration structure is correct"
        else
            print_error "Workflow configuration structure is incomplete"
            errors=$((errors + 1))
        fi
    else
        print_error "drops-gh.yaml not found"
        errors=$((errors + 1))
    fi
    
    return $errors
}

check_for_duplicate_files() {
    print_section "Checking for Duplicate Files"
    
    local errors=0
    
    # Look for any task-summary.md files that shouldn't exist
    if find . -name "task-summary.md" -type f | grep -q .; then
        print_error "Found task-summary.md files that should be removed:"
        find . -name "task-summary.md" -type f
        errors=$((errors + 1))
    else
        print_success "No unwanted task-summary.md files found"
    fi
    
    return $errors
}

# Main validation
main() {
    print_header "🚨 DYNAMIC WORKFLOW VALIDATION"
    echo
    
    local total_errors=0
    
    validate_dynamic_variables
    total_errors=$((total_errors + $?))
    echo
    
    validate_file_operations
    total_errors=$((total_errors + $?))
    echo
    
    validate_task_summary_removal
    total_errors=$((total_errors + $?))
    echo
    
    validate_workflow_configuration
    total_errors=$((total_errors + $?))
    echo
    
    check_for_duplicate_files
    total_errors=$((total_errors + $?))
    echo
    
    # Final result
    if [[ $total_errors -eq 0 ]]; then
        print_header "🎉 VALIDATION PASSED"
        print_success "All emergency fixes have been successfully applied!"
        print_success "The dynamic workflow system has been restored."
        echo
        print_status "Key improvements:"
        echo "  • Hard-coded phase folders replaced with dynamic variables"
        echo "  • File copy operations changed to move operations"
        echo "  • task-summary.md creation and validation removed"
        echo "  • Workflow is now truly dynamic and configurable"
        echo
        return 0
    else
        print_header "❌ VALIDATION FAILED"
        print_error "$total_errors error(s) found that need to be fixed"
        echo
        return 1
    fi
}

# Run validation
main "$@"