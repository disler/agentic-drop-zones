#!/bin/bash

# GitHub Issues Monitor Creation Script
# Creates a new GitHub issue monitor configuration interactively

# Source colors
source "$(dirname "$0")/colors.sh"

print_header "🔍 GitHub Issues Monitor Setup"

# Check if drops-gh.yaml exists, create if not
CONFIG_FILE="drops-gh.yaml"
if [ ! -f "$CONFIG_FILE" ]; then
    print_status "Creating new configuration file: $CONFIG_FILE"
    cat > "$CONFIG_FILE" << 'EOF'
github_issue_zones: []
EOF
fi

print_section "Monitor Configuration"

# Get monitor name
while true; do
    printf "${CYAN}Monitor name${RESET} (e.g., 'claudify-issues'): "
    read -r MONITOR_NAME
    
    if [ -z "$MONITOR_NAME" ]; then
        print_error "Monitor name cannot be empty"
        continue
    fi
    
    # Check if name already exists
    if grep -q "name: \"$MONITOR_NAME\"" "$CONFIG_FILE" 2>/dev/null; then
        print_error "Monitor name '$MONITOR_NAME' already exists"
        continue
    fi
    
    break
done

# Get description
printf "${CYAN}Description${RESET}: "
read -r DESCRIPTION
if [ -z "$DESCRIPTION" ]; then
    DESCRIPTION="Monitors GitHub issues for development"
fi

# Get repository path
while true; do
    printf "${CYAN}Repository path${RESET} (absolute path to git repo): "
    read -r REPO_PATH
    
    if [ -z "$REPO_PATH" ]; then
        print_error "Repository path cannot be empty"
        continue
    fi
    
    # Expand tilde
    REPO_PATH="${REPO_PATH/#\~/$HOME}"
    
    if [ ! -d "$REPO_PATH" ]; then
        print_error "Directory does not exist: $REPO_PATH"
        continue
    fi
    
    if [ ! -d "$REPO_PATH/.git" ]; then
        print_error "Not a git repository: $REPO_PATH"
        continue
    fi
    
    break
done

# Get issue labels
printf "${CYAN}Issue labels to monitor${RESET} (comma-separated, default: 'ready for development'): "
read -r LABELS_INPUT
if [ -z "$LABELS_INPUT" ]; then
    LABELS_INPUT="ready for development"
fi

# Convert comma-separated labels to YAML array
LABELS_YAML=""
IFS=',' read -ra LABELS_ARRAY <<< "$LABELS_INPUT"
for label in "${LABELS_ARRAY[@]}"; do
    # Trim whitespace
    label=$(echo "$label" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
    if [ -n "$LABELS_YAML" ]; then
        LABELS_YAML="$LABELS_YAML, "
    fi
    LABELS_YAML="$LABELS_YAML\"$label\""
done

# Get polling interval
printf "${CYAN}Polling interval in seconds${RESET} (default: 30): "
read -r POLLING_INTERVAL
if [ -z "$POLLING_INTERVAL" ]; then
    POLLING_INTERVAL=30
fi

# Validate polling interval is a number
if ! [[ "$POLLING_INTERVAL" =~ ^[0-9]+$ ]]; then
    print_error "Invalid polling interval. Using default: 30"
    POLLING_INTERVAL=30
fi

# Get agent model
printf "${CYAN}Agent model${RESET} (default: sonnet): "
read -r MODEL
if [ -z "$MODEL" ]; then
    MODEL="sonnet"
fi

# Get specs folder
printf "${CYAN}Specs folder name${RESET} (default: specs): "
read -r SPECS_FOLDER
if [ -z "$SPECS_FOLDER" ]; then
    SPECS_FOLDER="specs"
fi

# Get processing labels
printf "${CYAN}Label to add after processing${RESET} (default: analysis-complete): "
read -r ADD_LABEL
if [ -z "$ADD_LABEL" ]; then
    ADD_LABEL="analysis-complete"
fi

printf "${CYAN}Label to remove after processing${RESET} (default: ready for development): "
read -r REMOVE_LABEL
if [ -z "$REMOVE_LABEL" ]; then
    REMOVE_LABEL="ready for development"
fi

print_section "Creating Monitor Configuration"

# Create temporary file with new configuration
TEMP_CONFIG=$(mktemp)

# Read existing config and add new monitor
python3 << EOF
import yaml
import sys

config_file = "$CONFIG_FILE"
temp_file = "$TEMP_CONFIG"

# Load existing config
try:
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f) or {}
except:
    config = {}

# Ensure github_issue_zones exists
if 'github_issue_zones' not in config:
    config['github_issue_zones'] = []

# Create new monitor configuration
new_monitor = {
    'name': "$MONITOR_NAME",
    'description': "$DESCRIPTION",
    'repo_path': "$REPO_PATH",
    'issue_filter': {
        'labels': [$LABELS_YAML],
        'state': 'open'
    },
    'polling_interval': $POLLING_INTERVAL,
    'agent': {
        'type': 'claude_code',
        'prompt': '.claude/commands/analyze_issue.md',
        'model': "$MODEL",
        'mcp': '.mcp.json'
    },
    'output': {
        'specs_folder': "$SPECS_FOLDER",
        'file_pattern': 'issue-{issue_number}-{issue_title_slug}.md'
    },
    'processing': {
        'mark_as_processed': True,
        'add_label': "$ADD_LABEL",
        'remove_label': "$REMOVE_LABEL"
    }
}

# Add new monitor
config['github_issue_zones'].append(new_monitor)

# Write updated config
with open(temp_file, 'w') as f:
    yaml.dump(config, f, default_flow_style=False, indent=2)

print("Configuration updated successfully")
EOF

# Check if Python script succeeded
if [ $? -eq 0 ]; then
    mv "$TEMP_CONFIG" "$CONFIG_FILE"
    print_success "GitHub issue monitor '$MONITOR_NAME' created successfully!"
    
    print_section "Next Steps"
    echo "  1. Run: ${GREEN}make gh-issues-list${RESET} to see all monitors"
    echo "  2. Run: ${GREEN}make gh-run $MONITOR_NAME${RESET} to start this monitor"
    echo "  3. Run: ${GREEN}make gh-run-all${RESET} to start all monitors"
    echo ""
    echo "  Monitor will watch: ${YELLOW}$REPO_PATH${RESET}"
    echo "  For issues with labels: ${YELLOW}$LABELS_INPUT${RESET}"
    echo "  Polling every: ${YELLOW}$POLLING_INTERVAL seconds${RESET}"
else
    rm -f "$TEMP_CONFIG"
    print_error "Failed to create monitor configuration"
    exit 1
fi