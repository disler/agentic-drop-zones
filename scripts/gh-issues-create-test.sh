#!/bin/bash

# GitHub Issues Create Test Script
# Creates a test issue with proper label setup

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "🧪 Creating Test GitHub Issue"

# Check if config file exists
if [ ! -f "$CONFIG_FILE" ]; then
    print_error "No configuration file found: $CONFIG_FILE"
    exit 1
fi

# Get repository path from config
REPO_PATH=$(python3 << 'EOF'
import yaml
import sys

try:
    with open("drops-gh.yaml", 'r') as f:
        config = yaml.safe_load(f)
    
    if config and 'github_issue_zones' in config and config['github_issue_zones']:
        repo_path = config['github_issue_zones'][0].get('repo_path', '')
        labels = config['github_issue_zones'][0].get('issue_filter', {}).get('labels', [])
        print(f"{repo_path}|{','.join(labels)}")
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

# Parse the output
IFS='|' read -r REPO_PATH LABELS <<< "$REPO_PATH"
TARGET_LABEL=$(echo "$LABELS" | cut -d',' -f1)

print_section "Repository Information"
printf "📂 Repository: ${YELLOW}$REPO_PATH${RESET}\n"
printf "🏷️  Target Label: ${CYAN}\"$TARGET_LABEL\"${RESET}\n"

# Check if repository exists
if [ ! -d "$REPO_PATH" ]; then
    print_error "Repository directory does not exist: $REPO_PATH"
    exit 1
fi

# Change to repository directory
cd "$REPO_PATH" || exit 1

print_section "Label Setup"

# Check if label exists
if gh label list --json name | jq -e --arg label "$TARGET_LABEL" '.[] | select(.name == $label)' > /dev/null 2>&1; then
    print_success "Label \"$TARGET_LABEL\" already exists"
else
    print_status "Creating label \"$TARGET_LABEL\"..."
    if gh label create "$TARGET_LABEL" --description "Issues ready for development and analysis" --color "0e8a16"; then
        print_success "Label \"$TARGET_LABEL\" created successfully"
    else
        print_error "Failed to create label \"$TARGET_LABEL\""
        exit 1
    fi
fi

print_section "Creating Test Issue"

# Create the test issue
ISSUE_TITLE="Add user authentication system"
ISSUE_BODY="This is a test issue created by the Agentic GitHub Issues system.

## Requirements
- Implement JWT-based authentication
- Add login/logout functionality  
- Create user session management
- Add password reset capability

## Acceptance Criteria
- [ ] Users can register with email and password
- [ ] Users can log in with valid credentials
- [ ] Users can log out and invalidate sessions
- [ ] JWT tokens are properly validated
- [ ] Password reset flow works via email
- [ ] Session timeout is configurable

## Technical Notes
- Use industry-standard JWT libraries
- Implement proper password hashing (bcrypt)
- Add rate limiting for auth endpoints
- Include comprehensive error handling

This issue should be automatically processed by the monitoring system."

if ISSUE_URL=$(gh issue create --title "$ISSUE_TITLE" --body "$ISSUE_BODY" --label "$TARGET_LABEL"); then
    ISSUE_NUMBER=$(echo "$ISSUE_URL" | grep -o '[0-9]*$')
    print_success "Test issue created successfully!"
    printf "📋 Issue: ${CYAN}#$ISSUE_NUMBER${RESET}\n"
    printf "🔗 URL: ${GRAY}$ISSUE_URL${RESET}\n"
    printf "🏷️  Label: ${YELLOW}\"$TARGET_LABEL\"${RESET}\n"
    
    print_section "Next Steps"
    printf "⏱️  The monitoring system should detect this issue within ${YELLOW}30 seconds${RESET}\n"
    printf "🔍 Monitor progress with: ${GREEN}make gh-run-all${RESET}\n"
    printf "📊 Check status with: ${GREEN}make gh-issues-debug${RESET}\n"
else
    print_error "Failed to create test issue"
    exit 1
fi