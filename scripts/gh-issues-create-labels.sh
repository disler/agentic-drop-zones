#!/bin/bash

# Create missing GitHub labels script

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "🏷️  Creating Missing GitHub Labels"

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

# Change to repository directory
cd "$REPO_PATH" || exit 1

print_section "Creating Labels"

# Create "analysis-complete" label if it doesn't exist
if ! gh label list --json name | jq -e --arg label "analysis-complete" '.[] | select(.name == $label)' > /dev/null 2>&1; then
    print_status "Creating label \"analysis-complete\"..."
    if gh label create "analysis-complete" --description "Issues that have been analyzed and have implementation specs" --color "1d76db"; then
        print_success "Label \"analysis-complete\" created successfully"
    else
        print_error "Failed to create label \"analysis-complete\""
        exit 1
    fi
else
    print_success "Label \"analysis-complete\" already exists"
fi

# Create "in-progress" label for progress tracking
if ! gh label list --json name | jq -e --arg label "in-progress" '.[] | select(.name == $label)' > /dev/null 2>&1; then
    print_status "Creating label \"in-progress\"..."
    if gh label create "in-progress" --description "Issues currently being processed by the analysis system" --color "fbca04"; then
        print_success "Label \"in-progress\" created successfully"
    else
        print_error "Failed to create label \"in-progress\""
        exit 1
    fi
else
    print_success "Label \"in-progress\" already exists"
fi

# Create workflow phase labels
WORKFLOW_LABELS=(
    "tasks-complete:Issues with completed task breakdown:0052cc"
    "implementation-complete:Issues with completed implementation:5319e7"
    "tests-complete:Issues with completed test suite:1d76db"
    "workflow-complete:Issues with completed full workflow:28a745"
    "blocked:Issues blocked by missing dependencies:d73a4a"
)

for label_info in "${WORKFLOW_LABELS[@]}"; do
    IFS=':' read -r label_name label_desc label_color <<< "$label_info"
    
    if ! gh label list --json name | jq -e --arg label "$label_name" '.[] | select(.name == $label)' > /dev/null 2>&1; then
        print_status "Creating label \"$label_name\"..."
        if gh label create "$label_name" --description "$label_desc" --color "$label_color"; then
            print_success "Label \"$label_name\" created successfully"
        else
            print_error "Failed to create label \"$label_name\""
            exit 1
        fi
    else
        print_success "Label \"$label_name\" already exists"
    fi
done

print_success "All required workflow labels are now available!"