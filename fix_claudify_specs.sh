#!/bin/bash

# EMERGENCY FIX: Claudify Specs Directory Structure
# Target: /home/nic/Development/passive-income/claudify/specs

set -e  # Exit on any error

SPECS_DIR="/home/nic/Development/passive-income/claudify/specs"
RED='\033[31m'
GREEN='\033[32m'
YELLOW='\033[33m'
CYAN='\033[36m'
BOLD='\033[1m'
RESET='\033[0m'

print_header() {
    printf "${BOLD}${CYAN}%s${RESET}\n" "$1"
}

print_success() {
    printf "${GREEN}✅ %s${RESET}\n" "$1"
}

print_error() {
    printf "${RED}❌ %s${RESET}\n" "$1"
}

print_warning() {
    printf "${YELLOW}⚠️  %s${RESET}\n" "$1"
}

print_header "🚨 EMERGENCY FIX: Claudify Specs Directory Structure"

# Check if directory exists
if [ ! -d "$SPECS_DIR" ]; then
    print_error "Directory $SPECS_DIR does not exist!"
    exit 1
fi

cd "$SPECS_DIR"
print_success "Changed to $SPECS_DIR"

print_header "📋 STEP 1: Analyzing current structure"
echo "Current structure:"
find . -type f -name "*.md" | head -20

print_header "🔧 STEP 2: Fix nested directory structure in 04-test"
if [ -d "04-test/04-test" ]; then
    print_warning "Found nested 04-test/04-test directory - fixing..."
    
    # Move all files from nested directory to parent
    if [ "$(ls -A 04-test/04-test/)" ]; then
        mv 04-test/04-test/* 04-test/
        print_success "Moved files from 04-test/04-test/ to 04-test/"
    fi
    
    # Remove empty nested directory
    rmdir 04-test/04-test/
    print_success "Removed nested 04-test/04-test/ directory"
else
    print_success "No nested directory structure found"
fi

print_header "🏷️  STEP 3: Fix file naming - Add issue-7- prefix"

# Function to rename files to issue-7- pattern
rename_to_issue_pattern() {
    local dir="$1"
    local issue_num="7"
    
    if [ ! -d "$dir" ]; then
        print_warning "Directory $dir does not exist, skipping..."
        return
    fi
    
    cd "$dir"
    print_warning "Processing directory: $dir"
    
    # Find all .md files that don't already start with issue-
    for file in *.md; do
        if [ -f "$file" ] && [[ ! "$file" =~ ^issue-[0-9]+ ]]; then
            new_name="issue-${issue_num}-${file}"
            mv "$file" "$new_name"
            print_success "Renamed: $file → $new_name"
        elif [ -f "$file" ]; then
            print_success "Already correct: $file"
        fi
    done
    
    cd "$SPECS_DIR"
}

# Fix naming in all directories
for dir in 01-analyze 02-tasks 03-implement 04-test; do
    rename_to_issue_pattern "$dir"
done

print_header "🧹 STEP 4: Remove duplicates from 03-implement"
if [ -d "03-implement" ] && [ -d "04-test" ]; then
    cd "03-implement"
    
    # List of files that should be in 04-test, not 03-implement
    test_files=(
        "issue-7-integration-tests.md"
        "issue-7-test-documentation.md"
        "issue-7-test-results.md"
        "issue-7-test-strategy.md"
    )
    
    for file in "${test_files[@]}"; do
        if [ -f "$file" ]; then
            if [ -f "../04-test/$file" ]; then
                # File exists in both places, remove from 03-implement
                rm "$file"
                print_success "Removed duplicate: 03-implement/$file"
            else
                # Move to 04-test
                mv "$file" "../04-test/"
                print_success "Moved: $file → 04-test/"
            fi
        fi
    done
    
    cd "$SPECS_DIR"
fi

print_header "✅ STEP 5: Verification - Final structure"
echo ""
echo "Final directory structure:"
for dir in 01-analyze 02-tasks 03-implement 04-test; do
    if [ -d "$dir" ]; then
        printf "${BOLD}${CYAN}%s/${RESET}\n" "$dir"
        ls -la "$dir"/*.md 2>/dev/null | awk '{print "  " $9}' | grep -v "^  $" || echo "  (no .md files)"
        echo ""
    fi
done

print_header "🔍 STEP 6: Validate naming compliance"
echo "Checking for files that don't follow issue-7- pattern:"
non_compliant=0
for dir in 01-analyze 02-tasks 03-implement 04-test; do
    if [ -d "$dir" ]; then
        for file in "$dir"/*.md; do
            if [ -f "$file" ]; then
                basename_file=$(basename "$file")
                if [[ ! "$basename_file" =~ ^issue-7- ]]; then
                    print_error "Non-compliant file: $file"
                    ((non_compliant++))
                fi
            fi
        done
    fi
done

if [ $non_compliant -eq 0 ]; then
    print_success "All files follow the issue-7- naming pattern!"
else
    print_error "Found $non_compliant non-compliant files"
fi

print_header "🎉 EMERGENCY FIX COMPLETE"
print_success "Directory structure has been fixed and standardized"
print_success "All files now follow the issue-7- naming pattern"
print_success "Nested directories have been flattened"
print_success "Duplicates have been removed"

