#!/bin/bash

# VERIFICATION: Claudify Specs Directory Structure
# Target: /home/nic/Development/passive-income/claudify/specs

SPECS_DIR="/home/nic/Development/passive-income/claudify/specs"
GREEN='\033[32m'
RED='\033[31m'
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

print_header "🔍 VERIFICATION: Claudify Specs Directory Structure"

if [ ! -d "$SPECS_DIR" ]; then
    print_error "Directory $SPECS_DIR does not exist!"
    exit 1
fi

cd "$SPECS_DIR"

print_header "📊 CURRENT STRUCTURE ANALYSIS"

# Check for nested directories
nested_dirs=$(find . -type d -name "04-test" | wc -l)
if [ $nested_dirs -gt 1 ]; then
    print_error "Still has nested directories!"
    find . -type d -name "04-test"
else
    print_success "No nested directories found"
fi

# Check file naming compliance
print_header "📝 FILE NAMING COMPLIANCE CHECK"

total_files=0
compliant_files=0
non_compliant_files=()

for dir in 01-analyze 02-tasks 03-implement 04-test; do
    if [ -d "$dir" ]; then
        printf "\n${BOLD}Checking $dir/${RESET}\n"
        for file in "$dir"/*.md; do
            if [ -f "$file" ]; then
                ((total_files++))
                basename_file=$(basename "$file")
                if [[ "$basename_file" =~ ^issue-7- ]]; then
                    ((compliant_files++))
                    printf "  ${GREEN}✅${RESET} %s\n" "$basename_file"
                else
                    non_compliant_files+=("$file")
                    printf "  ${RED}❌${RESET} %s\n" "$basename_file"
                fi
            fi
        done
    fi
done

print_header "📈 COMPLIANCE SUMMARY"
printf "Total files: %d\n" $total_files
printf "Compliant files: %d\n" $compliant_files
printf "Non-compliant files: %d\n" $((total_files - compliant_files))

if [ $compliant_files -eq $total_files ]; then
    print_success "🎉 ALL FILES ARE COMPLIANT!"
else
    print_error "❌ COMPLIANCE ISSUES FOUND:"
    for file in "${non_compliant_files[@]}"; do
        echo "  - $file"
    done
fi

print_header "📁 EXPECTED vs ACTUAL STRUCTURE"
echo ""
echo "Expected structure for 04-test/:"
cat << 'EXPECTED'
04-test/
├── issue-7-add-health-check-endpoint.md
├── issue-7-task-1-analyze-current-health-endpoint.md
├── issue-7-task-2-implement-simplified-format.md
├── issue-7-task-3-add-comprehensive-tests.md
├── issue-7-task-4-update-documentation.md
├── issue-7-task-5-deployment-validation.md
├── issue-7-implementation-summary.md
├── issue-7-integration-tests.md
├── issue-7-test-documentation.md
├── issue-7-test-results.md
└── issue-7-test-strategy.md
EXPECTED

echo ""
echo "Actual structure for 04-test/:"
if [ -d "04-test" ]; then
    ls -1 04-test/*.md 2>/dev/null | sed 's|04-test/|├── |' | sed '$s/├── /└── /' || echo "No .md files found"
else
    echo "Directory 04-test/ does not exist"
fi

