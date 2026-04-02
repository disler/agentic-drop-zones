#!/bin/bash

# GitHub Issues Reset Script
# Resets an issue to the beginning of the workflow

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "🔄 Reset GitHub Issue to Workflow Start"

if [ -z "$1" ]; then
    print_error "Usage: $0 <issue_number>"
    echo "  Example: $0 6"
    exit 1
fi

ISSUE_NUMBER="$1"

# Get repository path from config
REPO_PATH=$(python3 << 'EOF'
import yaml
import sys

try:
    with open("drops-gh.yaml", 'r') as f:
        config = yaml.safe_load(f)
    
    if config and 'github_issue_zones' in config and config['github_issue_zones']:
        repo_path = config['github_issue_zones'][0].get('repo_path', '')
        print(repo_path)
    else:
        sys.exit(1)
except:
    sys.exit(1)
EOF
)

if [ $? -ne 0 ] || [ -z "$REPO_PATH" ]; then
    print_error "Could not extract repository path from configuration"
    exit 1
fi

print_section "Repository Information"
printf "📂 Repository: ${YELLOW}$REPO_PATH${RESET}\n"
printf "🔢 Issue Number: ${CYAN}#$ISSUE_NUMBER${RESET}\n"

# Change to repository directory
cd "$REPO_PATH" || exit 1

print_section "Current Issue Status"

# Get current issue info
ISSUE_INFO=$(gh issue view "$ISSUE_NUMBER" --json labels,title,state 2>/dev/null)
if [ $? -ne 0 ]; then
    print_error "Issue #$ISSUE_NUMBER not found"
    exit 1
fi

ISSUE_TITLE=$(echo "$ISSUE_INFO" | jq -r '.title')
ISSUE_STATE=$(echo "$ISSUE_INFO" | jq -r '.state')
CURRENT_LABELS=$(echo "$ISSUE_INFO" | jq -r '.labels[].name' | tr '\n' ' ')

printf "📋 Title: ${CYAN}$ISSUE_TITLE${RESET}\n"
printf "📊 State: ${YELLOW}$ISSUE_STATE${RESET}\n"
printf "🏷️  Current Labels: ${GRAY}$CURRENT_LABELS${RESET}\n"

print_section "Resetting Issue"

# Remove all workflow-related labels
WORKFLOW_LABELS=(
    "analysis-complete"
    "tasks-complete" 
    "implementation-complete"
    "tests-complete"
    "workflow-complete"
    "in-progress"
    "blocked"
)

for label in "${WORKFLOW_LABELS[@]}"; do
    if echo "$CURRENT_LABELS" | grep -q "$label"; then
        print_status "Removing label: $label"
        gh issue edit "$ISSUE_NUMBER" --remove-label "$label" 2>/dev/null || true
    fi
done

# Add the starting workflow label
print_status "Adding starting label: ready for development"
gh issue edit "$ISSUE_NUMBER" --add-label "ready for development"

# Reopen issue if it's closed
if [ "$ISSUE_STATE" = "closed" ]; then
    print_status "Reopening issue"
    gh issue reopen "$ISSUE_NUMBER"
fi

# Post reset comment
gh issue comment "$ISSUE_NUMBER" --body "🔄 **Issue Reset to Workflow Start**

This issue has been reset to the beginning of the development workflow.

**Reset Actions:**
- ✅ Removed all workflow progress labels
- ✅ Added 'ready for development' label
- ✅ Issue reopened (if needed)

**Next Steps:**
The issue will now be picked up by the analyze phase and progress through the complete workflow:
1. **Analyze** → Creates comprehensive analysis
2. **Tasks** → Breaks down into numbered tasks
3. **Implement** → Implements tasks sequentially  
4. **Test** → Creates and runs test suite
5. **Document** → Creates complete documentation

The workflow monitor should detect this issue within 30 seconds."

print_success "Issue #$ISSUE_NUMBER has been reset to workflow start!"
printf "🎯 The issue is now ready to be processed by the analyze phase\n"