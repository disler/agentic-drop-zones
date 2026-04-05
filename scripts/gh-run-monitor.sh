#!/bin/bash

# GitHub Issues Monitor Run Script
# Runs a specific GitHub issue monitor by name

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"
MONITOR_NAME="$1"

if [ -z "$MONITOR_NAME" ]; then
    print_error "Monitor name not specified"
    echo "  Usage: $0 <monitor_name>"
    echo "  Run: ${GREEN}make gh-issues-list${RESET} to see available monitors"
    exit 1
fi

print_header "🚀 Running GitHub Issues Monitor: $MONITOR_NAME"

# Check if config file exists
if [ ! -f "$CONFIG_FILE" ]; then
    print_error "No configuration file found: $CONFIG_FILE"
    echo "  Run: ${GREEN}make gh-issues${RESET} to create your first monitor"
    exit 1
fi

# Validate monitor exists and create temporary config with just that monitor
python3 << EOF
import yaml
import sys
import tempfile
import os

config_file = "$CONFIG_FILE"
monitor_name = "$MONITOR_NAME"

try:
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'github_issue_zones' not in config or not config['github_issue_zones']:
        print("❌ No GitHub issue monitors configured")
        sys.exit(1)
    
    monitors = config['github_issue_zones']
    
    # Find the specified monitor
    target_monitor = None
    for monitor in monitors:
        if monitor.get('name') == monitor_name:
            target_monitor = monitor
            break
    
    if not target_monitor:
        print(f"❌ Monitor '{monitor_name}' not found")
        print("Available monitors:")
        for monitor in monitors:
            name = monitor.get('name', 'Unnamed')
            print(f"  • {name}")
        sys.exit(1)
    
    # Validate repository path
    repo_path = target_monitor.get('repo_path', '')
    if not os.path.exists(repo_path):
        print(f"❌ Repository path does not exist: {repo_path}")
        sys.exit(1)
    
    if not os.path.exists(os.path.join(repo_path, '.git')):
        print(f"❌ Not a git repository: {repo_path}")
        sys.exit(1)
    
    # Create temporary config with just this monitor
    temp_config = {
        'github_issue_zones': [target_monitor]
    }
    
    # Write to temporary file
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False)
    yaml.dump(temp_config, temp_file, default_flow_style=False, indent=2)
    temp_file.close()
    
    print(f"✅ Found monitor: {monitor_name}")
    print(f"📂 Repository: {repo_path}")
    
    # Get monitor details
    issue_filter = target_monitor.get('issue_filter', {})
    labels = issue_filter.get('labels', [])
    polling = target_monitor.get('polling_interval', 30)
    
    print(f"🏷️  Labels: {', '.join(labels)}")
    print(f"⏱️  Polling: {polling}s")
    print(f"📄 Temp config: {temp_file.name}")
    
    # Output the temp file path for the shell script
    print(f"TEMP_CONFIG_FILE={temp_file.name}")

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

# Capture the output and extract the temp config file path
PYTHON_OUTPUT=$(python3 << EOF
import yaml
import sys
import tempfile
import os

config_file = "$CONFIG_FILE"
monitor_name = "$MONITOR_NAME"

try:
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    monitors = config['github_issue_zones']
    
    # Find the specified monitor
    target_monitor = None
    for monitor in monitors:
        if monitor.get('name') == monitor_name:
            target_monitor = monitor
            break
    
    if not target_monitor:
        sys.exit(1)
    
    # Create temporary config with just this monitor
    temp_config = {
        'github_issue_zones': [target_monitor]
    }
    
    # Write to temporary file
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False)
    yaml.dump(temp_config, temp_file, default_flow_style=False, indent=2)
    temp_file.close()
    
    print(temp_file.name)

except:
    sys.exit(1)
EOF
)

if [ $? -ne 0 ] || [ -z "$PYTHON_OUTPUT" ]; then
    print_error "Failed to create temporary configuration"
    exit 1
fi

TEMP_CONFIG_FILE="$PYTHON_OUTPUT"

# Environment variables will be checked by the Python script

print_section "Starting Monitor"
print_status "Press Ctrl+C to stop monitoring"
echo ""

# Function to cleanup temp file on exit
cleanup() {
    print_status "Cleaning up temporary files..."
    rm -f "$TEMP_CONFIG_FILE"
}

# Set trap to cleanup on exit
trap cleanup EXIT INT TERM

# Run the GitHub issues monitoring system with the temporary config
DROPS_GH_CONFIG="$TEMP_CONFIG_FILE" uv run sfs_agentic_gh_issues.py