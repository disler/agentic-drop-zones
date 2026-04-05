#!/bin/bash

# Agentic Drop Zone Run Script
# Runs a specific drop zone by name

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

# Function to check if drop zone exists
check_dropzone_exists() {
    local zone_name="$1"
    
    python3 << EOF
import yaml
import sys

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        sys.exit(1)
    
    zones = config['drop_zones']
    
    for zone in zones:
        if zone.get('name') == '$zone_name':
            sys.exit(0)
    
    sys.exit(1)

except Exception:
    sys.exit(1)
EOF
}

# Function to get drop zone details
get_dropzone_details() {
    local zone_name="$1"
    
    python3 << EOF
import yaml
import sys

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        sys.exit(1)
    
    zones = config['drop_zones']
    
    for zone in zones:
        if zone.get('name') == '$zone_name':
            agent = zone.get('agent', 'claude_code')
            model = zone.get('model', 'sonnet')
            color = zone.get('color', 'cyan')
            zone_dirs = zone.get('zone_dirs', [])
            file_patterns = zone.get('file_patterns', [])
            events = zone.get('events', ['created'])
            
            print(f"AGENT:{agent}")
            print(f"MODEL:{model}")
            print(f"COLOR:{color}")
            print(f"DIRS:{','.join(zone_dirs)}")
            print(f"PATTERNS:{','.join(file_patterns)}")
            print(f"EVENTS:{','.join(events)}")
            sys.exit(0)
    
    sys.exit(1)

except Exception as e:
    print(f"ERROR:{e}", file=sys.stderr)
    sys.exit(1)
EOF
}

# Function to check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if uv is available
    if ! command -v uv >/dev/null 2>&1; then
        print_error "uv is not installed. Please run 'make install' first."
        exit 1
    fi
    
    # Check if main script exists
    if [ ! -f "sfs_agentic_drop_zone.py" ]; then
        print_error "Main script not found. Please ensure you're in the correct directory."
        exit 1
    fi
    
    # Check if .env file exists and has required variables
    if [ ! -f ".env" ]; then
        print_warning ".env file not found. Some features may not work."
    else
        if ! grep -q "ANTHROPIC_API_KEY=" .env; then
            print_warning "ANTHROPIC_API_KEY not found in .env file"
        fi
    fi
    
    print_success "Prerequisites check completed"
}

# Function to create necessary directories
create_directories() {
    local zone_dirs="$1"
    
    if [ -n "$zone_dirs" ]; then
        IFS=',' read -ra DIRS <<< "$zone_dirs"
        for dir in "${DIRS[@]}"; do
            if [ ! -d "$dir" ]; then
                print_status "Creating directory: $dir"
                mkdir -p "$dir"
                if [ $? -eq 0 ]; then
                    print_success "Created directory: $dir"
                else
                    print_error "Failed to create directory: $dir"
                fi
            fi
        done
    fi
}

# Function to display zone information
display_zone_info() {
    local zone_name="$1"
    local agent="$2"
    local model="$3"
    local color="$4"
    local zone_dirs="$5"
    local file_patterns="$6"
    local events="$7"
    
    # Color mapping
    local color_code=""
    case "$color" in
        "red") color_code="${RED}" ;;
        "green") color_code="${GREEN}" ;;
        "yellow") color_code="${YELLOW}" ;;
        "blue") color_code="${BLUE}" ;;
        "magenta") color_code="${MAGENTA}" ;;
        "cyan") color_code="${CYAN}" ;;
        *) color_code="${CYAN}" ;;
    esac
    
    print_header "🚀 Starting Drop Zone"
    print_header "═══════════════════════"
    echo ""
    printf "${BOLD}${color_code}Zone:${RESET} $zone_name\n"
    printf "${BOLD}Agent:${RESET} $agent ($model)\n"
    printf "${BOLD}Directories:${RESET} $zone_dirs\n"
    printf "${BOLD}File Patterns:${RESET} $file_patterns\n"
    printf "${BOLD}Events:${RESET} $events\n"
    echo ""
    print_status "Drop zone is now monitoring for file events..."
    print_status "Press Ctrl+C to stop monitoring"
    echo ""
}

# Function to run the drop zone
run_dropzone() {
    local zone_name="$1"
    
    # Check if zone exists
    if ! check_dropzone_exists "$zone_name"; then
        print_error "Drop zone '$zone_name' not found"
        echo ""
        print_status "Available drop zones:"
        ./scripts/dropzone-list.sh
        exit 1
    fi
    
    # Get zone details
    local zone_details=$(get_dropzone_details "$zone_name")
    if [ $? -ne 0 ]; then
        print_error "Failed to get drop zone details"
        exit 1
    fi
    
    # Parse details
    local agent=$(echo "$zone_details" | grep "^AGENT:" | cut -d':' -f2)
    local model=$(echo "$zone_details" | grep "^MODEL:" | cut -d':' -f2)
    local color=$(echo "$zone_details" | grep "^COLOR:" | cut -d':' -f2)
    local zone_dirs=$(echo "$zone_details" | grep "^DIRS:" | cut -d':' -f2)
    local file_patterns=$(echo "$zone_details" | grep "^PATTERNS:" | cut -d':' -f2)
    local events=$(echo "$zone_details" | grep "^EVENTS:" | cut -d':' -f2)
    
    # Check prerequisites
    check_prerequisites
    
    # Create directories if needed
    create_directories "$zone_dirs"
    
    # Display zone information
    display_zone_info "$zone_name" "$agent" "$model" "$color" "$zone_dirs" "$file_patterns" "$events"
    
    # Create a temporary drops.yaml with only this zone
    local temp_config="temp_drops_$(date +%s).yaml"
    
    python3 << EOF
import yaml

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        exit(1)
    
    # Find the specific zone
    target_zone = None
    for zone in config['drop_zones']:
        if zone.get('name') == '$zone_name':
            target_zone = zone
            break
    
    if target_zone:
        # Create config with only this zone
        single_zone_config = {'drop_zones': [target_zone]}
        
        with open('$temp_config', 'w') as f:
            yaml.dump(single_zone_config, f, default_flow_style=False, sort_keys=False)
        
        print("SUCCESS")
    else:
        print("ZONE_NOT_FOUND")

except Exception as e:
    print(f"ERROR:{e}")
EOF
    
    local result=$(python3 << EOF
import yaml

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        print("ERROR")
        exit()
    
    # Find the specific zone
    target_zone = None
    for zone in config['drop_zones']:
        if zone.get('name') == '$zone_name':
            target_zone = zone
            break
    
    if target_zone:
        # Create config with only this zone
        single_zone_config = {'drop_zones': [target_zone]}
        
        with open('$temp_config', 'w') as f:
            yaml.dump(single_zone_config, f, default_flow_style=False, sort_keys=False)
        
        print("SUCCESS")
    else:
        print("ZONE_NOT_FOUND")

except Exception as e:
    print("ERROR")
EOF
)
    
    if [ "$result" = "SUCCESS" ]; then
        # Run with the temporary config
        print_status "Starting monitoring with uv..."
        
        # Set environment variable to use temporary config
        export DROPS_CONFIG="$temp_config"
        
        # Modify the Python script call to use the temporary config
        python3 << EOF > temp_runner.py
import os
import sys

# Modify the config file path in the main script
with open('sfs_agentic_drop_zone.py', 'r') as f:
    content = f.read()

# Replace the default config file
modified_content = content.replace(
    'config_file=Path("drops.yaml")',
    'config_file=Path("$temp_config")'
)

with open('temp_runner.py', 'w') as f:
    f.write(modified_content)
EOF
        
        # Run the modified script
        trap "cleanup_temp_files" EXIT INT TERM
        
        uv run temp_runner.py
        
    else
        print_error "Failed to create temporary configuration"
        exit 1
    fi
}

# Function to cleanup temporary files
cleanup_temp_files() {
    print_status "Cleaning up temporary files..."
    rm -f temp_drops_*.yaml temp_runner.py
    print_success "Cleanup completed"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 <zone_name>"
    echo ""
    echo "Examples:"
    echo "  $0 'Echo Drop Zone'"
    echo "  $0 'Image Generation Drop Zone'"
    echo ""
    echo "Use 'make dropzone-list' to see available drop zones"
}

# Main function
main() {
    local zone_name="$1"
    
    if [ -z "$zone_name" ]; then
        print_error "Zone name is required"
        echo ""
        show_usage
        exit 1
    fi
    
    # Check if drops.yaml exists
    if [ ! -f "drops.yaml" ]; then
        print_error "drops.yaml not found. Please run 'make install' first."
        exit 1
    fi
    
    run_dropzone "$zone_name"
}

# Run main function
main "$@"