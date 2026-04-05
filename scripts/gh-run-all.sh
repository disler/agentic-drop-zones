#!/bin/bash

# GitHub Issues Monitor Run All Script
# Runs all configured GitHub issue monitors

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "🚀 Running All GitHub Issues Monitors"

# Check if config file exists
if [ ! -f "$CONFIG_FILE" ]; then
    print_error "No configuration file found: $CONFIG_FILE"
    echo "  Run: ${GREEN}make gh-issues${RESET} to create your first monitor"
    exit 1
fi

# Check if there are any monitors configured
python3 << 'EOF'
import yaml
import sys

config_file = "drops-gh.yaml"

try:
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'github_issue_zones' not in config or not config['github_issue_zones']:
        print("❌ No GitHub issue monitors configured")
        print("  Run: make gh-issues to create your first monitor")
        sys.exit(1)
    
    monitors = config['github_issue_zones']
    print(f"📊 Found {len(monitors)} configured monitor(s)")
    
    for monitor in monitors:
        name = monitor.get('name', 'Unnamed')
        repo_path = monitor.get('repo_path', 'Unknown')
        print(f"  • {name} → {repo_path}")

except FileNotFoundError:
    print("❌ Configuration file not found: drops-gh.yaml")
    sys.exit(1)
except yaml.YAMLError as e:
    print(f"❌ Error parsing configuration file: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
EOF

# Check if Python script succeeded
if [ $? -ne 0 ]; then
    exit 1
fi

print_section "Starting Monitors"

# Environment variables will be checked by the Python script

print_status "Configuration: $CONFIG_FILE"
print_status "Press Ctrl+C to stop all monitors"
echo ""

# Run the GitHub issues monitoring system
uv run sfs_agentic_gh_issues.py