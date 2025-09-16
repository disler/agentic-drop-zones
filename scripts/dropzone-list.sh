#!/bin/bash

# Agentic Drop Zone List Script
# Lists all configured drop zones with details

# Color definitions
RED='\033[31m'
GREEN='\033[32m'
YELLOW='\033[33m'
CYAN='\033[36m'       # Headers and status
GRAY='\033[90m'       # Secondary text
CYAN='\033[36m'
BOLD='\033[1m'
RESET='\033[0m'

# Function to print colored output
print_status() {
    printf "${CYAN}ℹ️  %s${RESET}\n" "$1"
}

print_success() {
    printf "${GREEN}✅ %s${RESET}\n" "$1"
}

print_warning() {
    printf "${YELLOW}⚠️  %s${RESET}\n" "$1"
}

print_error() {
    printf "${RED}❌ %s${RESET}\n" "$1"
}

print_header() {
    printf "${BOLD}${CYAN}%s${RESET}\n" "$1"
}

# Function to extract drop zone information using Python
list_dropzones() {
    python3 << 'EOF'
import yaml
import sys
import os

def load_config():
    try:
        with open('drops.yaml', 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print("❌ drops.yaml not found")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"❌ Error parsing drops.yaml: {e}")
        sys.exit(1)

def format_list(items):
    if isinstance(items, list):
        return ", ".join(items)
    return str(items)

def check_directory_exists(path, auto_create=False):
    if os.path.exists(path):
        return "✅"
    elif auto_create:
        try:
            os.makedirs(path, exist_ok=True)
            return "✅"
        except Exception:
            return "❌"
    else:
        return "❌"

def main():
    config = load_config()
    
    if not config or 'drop_zones' not in config:
        print("❌ No drop zones configured")
        return
    
    drop_zones = config['drop_zones']
    
    if not drop_zones:
        print("❌ No drop zones found in configuration")
        return
    
    print(f"\033[1m\033[36m📋 Configured Drop Zones ({len(drop_zones)} total)\033[0m")
    print("\033[36m" + "═" * 50 + "\033[0m")
    print()
    
    for i, zone in enumerate(drop_zones, 1):
        name = zone.get('name', 'Unnamed')
        agent = zone.get('agent', 'unknown')
        model = zone.get('model', 'default')
        color = zone.get('color', 'cyan')
        file_patterns = format_list(zone.get('file_patterns', []))
        events = format_list(zone.get('events', []))
        zone_dirs = zone.get('zone_dirs', [])
        prompt = zone.get('reusable_prompt', 'unknown')
        mcp = zone.get('mcp_server_file', None)
        auto_create = zone.get('create_zone_dir_if_not_exists', False)
        
        # Professional color scheme - use cyan for all zone names
        print(f"\033[36m{i}. {name}\033[0m")
        print(f"   \033[90mAgent:\033[0m {agent} ({model})")
        print(f"   \033[90mPatterns:\033[0m {file_patterns}")
        print(f"   \033[90mEvents:\033[0m {events}")
        print(f"   \033[90mPrompt:\033[0m {prompt}")
        
        if mcp:
            print(f"   \033[90mMCP:\033[0m {mcp}")
        
        print(f"   \033[90mDirectories:\033[0m")
        for zone_dir in zone_dirs:
            status = check_directory_exists(zone_dir, auto_create)
            print(f"     {status} {zone_dir}")
        
        if auto_create:
            print(f"   \033[90mAuto-create:\033[0m ✅ Enabled")
        
        print()

if __name__ == "__main__":
    main()
EOF
}

# Function to show usage statistics
show_statistics() {
    print_header "📊 Drop Zone Statistics"
    
    python3 << 'EOF'
import yaml
import os
from collections import Counter

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        print("No statistics available")
        exit()
    
    zones = config['drop_zones']
    
    # Count by agent type
    agents = Counter(zone.get('agent', 'unknown') for zone in zones)
    print(f"\033[36mAgent Distribution:\033[0m")
    for agent, count in agents.items():
        print(f"  \033[32m{agent}\033[0m: {count}")
    
    print()
    
    # Directory status
    total_dirs = 0
    existing_dirs = 0
    
    for zone in zones:
        zone_dirs = zone.get('zone_dirs', [])
        total_dirs += len(zone_dirs)
        existing_dirs += sum(1 for d in zone_dirs if os.path.exists(d))
    
    print(f"\033[36mDirectory Status:\033[0m")
    print(f"  Total directories: \033[33m{total_dirs}\033[0m")
    print(f"  Existing directories: \033[32m{existing_dirs}\033[0m")
    print(f"  Missing directories: \033[31m{total_dirs - existing_dirs}\033[0m")

except Exception as e:
    print(f"Error generating statistics: {e}")
EOF
}

# Main function
main() {
    # Check if drops.yaml exists
    if [ ! -f "drops.yaml" ]; then
        print_error "drops.yaml not found. Please run 'make install' first."
        exit 1
    fi
    
    list_dropzones
    echo ""
    show_statistics
    
    echo ""
    print_header "💡 Quick Commands:"
    printf "  \033[32mmake run\033[0m \033[33m'<zone_name>'\033[0m     - Run a specific drop zone\n"
    printf "  \033[32mmake run-all\033[0m              - Run all drop zones\n"
    printf "  \033[32mmake dropzone\033[0m             - Create a new drop zone\n"
    printf "  \033[32mmake dropzone-delete\033[0m      - Delete a drop zone\n"
}

# Run main function
main "$@"