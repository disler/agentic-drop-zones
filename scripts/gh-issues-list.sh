#!/bin/bash

# GitHub Issues Monitor List Script
# Lists all configured GitHub issue monitors

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "📋 GitHub Issues Monitors"

# Check if config file exists
if [ ! -f "$CONFIG_FILE" ]; then
    print_error "No configuration file found: $CONFIG_FILE"
    echo "  Run: ${GREEN}make gh-issues${RESET} to create your first monitor"
    exit 1
fi

# Check if file is empty or has no monitors
if ! grep -q "github_issue_zones:" "$CONFIG_FILE" 2>/dev/null; then
    print_error "No GitHub issue monitors configured"
    echo "  Run: ${GREEN}make gh-issues${RESET} to create your first monitor"
    exit 1
fi

# Parse YAML and generate output data
MONITOR_DATA=$(python3 << 'EOF'
import yaml
import sys
import os

config_file = "drops-gh.yaml"

try:
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'github_issue_zones' not in config:
        print("ERROR:No GitHub issue monitors configured")
        sys.exit(1)
    
    monitors = config['github_issue_zones']
    
    if not monitors:
        print("ERROR:No GitHub issue monitors configured")
        sys.exit(1)
    
    print(f"COUNT:{len(monitors)}")
    
    for i, monitor in enumerate(monitors, 1):
        name = monitor.get('name', 'Unnamed')
        description = monitor.get('description', 'No description')
        repo_path = monitor.get('repo_path', 'Unknown')
        
        # Check if repository exists
        repo_status = "✅" if os.path.exists(repo_path) else "❌"
        
        # Get issue filter info
        issue_filter = monitor.get('issue_filter', {})
        labels = issue_filter.get('labels', [])
        state = issue_filter.get('state', 'open')
        polling = monitor.get('polling_interval', 30)
        
        # Get agent info
        agent = monitor.get('agent', {})
        model = agent.get('model', 'sonnet')
        
        # Get output info
        output = monitor.get('output', {})
        specs_folder = output.get('specs_folder', 'specs')
        
        print(f"MONITOR:{i}:{name}:{description}:{repo_path}:{repo_status}:{','.join(labels)}:{state}:{polling}:{model}:{specs_folder}")

except FileNotFoundError:
    print("ERROR:Configuration file not found: drops-gh.yaml")
    sys.exit(1)
except yaml.YAMLError as e:
    print(f"ERROR:Error parsing configuration file: {e}")
    sys.exit(1)
except Exception as e:
    print(f"ERROR:Error: {e}")
    sys.exit(1)
EOF
)

# Check if Python script succeeded
if [ $? -ne 0 ]; then
    ERROR_MSG=$(echo "$MONITOR_DATA" | grep "^ERROR:" | cut -d: -f2-)
    print_error "$ERROR_MSG"
    exit 1
fi

# Parse the output
COUNT=$(echo "$MONITOR_DATA" | grep "^COUNT:" | cut -d: -f2)
printf "${CYAN}📊 Found ${COUNT} configured monitor(s):${RESET}\n"
printf "\n"

# Display each monitor
echo "$MONITOR_DATA" | grep "^MONITOR:" | while IFS=: read -r prefix num name description repo_path repo_status labels state polling model specs_folder; do
    printf "  ${num}. ${BOLD}${CYAN}${name}${RESET}\n"
    printf "     ${GRAY}${description}${RESET}\n"
    printf "     📂 Repository: ${repo_status} ${repo_path}\n"
    printf "     🏷️  Labels: ${labels} (${state})\n"
    printf "     ⏱️  Polling: ${polling}s | 🤖 Model: ${model} | 📁 Output: ${specs_folder}/\n"
    printf "\n"
done

if [ $? -eq 0 ]; then
    print_section "Available Commands"
    printf "  ${GREEN}make gh-run${RESET} ${YELLOW}<name>${RESET}     - Run a specific monitor\n"
    printf "  ${GREEN}make gh-run-all${RESET}        - Run all monitors\n"
    printf "  ${GREEN}make gh-issues${RESET}         - Create a new monitor\n"
    printf "  ${GREEN}make gh-issues-delete${RESET}  - Delete a monitor\n"
fi