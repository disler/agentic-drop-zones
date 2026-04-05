#!/bin/bash

# Agentic Drop Zone Run All Script
# Runs all configured drop zones simultaneously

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

# Function to get all drop zones
get_all_dropzones() {
    python3 << 'EOF'
import yaml
import sys

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        print("ERROR:No drop zones configured")
        sys.exit(1)
    
    zones = config['drop_zones']
    
    if not zones:
        print("ERROR:No drop zones found")
        sys.exit(1)
    
    for zone in zones:
        name = zone.get('name', 'Unnamed')
        agent = zone.get('agent', 'claude_code')
        model = zone.get('model', 'sonnet')
        color = zone.get('color', 'cyan')
        zone_dirs = zone.get('zone_dirs', [])
        
        print(f"ZONE:{name}|{agent}|{model}|{color}|{','.join(zone_dirs)}")

except Exception as e:
    print(f"ERROR:{e}")
    sys.exit(1)
EOF
}

# Function to create all necessary directories
create_all_directories() {
    print_status "Creating necessary directories..."
    
    python3 << 'EOF'
import yaml
import os

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        exit(1)
    
    zones = config['drop_zones']
    
    for zone in zones:
        zone_dirs = zone.get('zone_dirs', [])
        auto_create = zone.get('create_zone_dir_if_not_exists', False)
        
        if auto_create:
            for zone_dir in zone_dirs:
                if not os.path.exists(zone_dir):
                    try:
                        os.makedirs(zone_dir, exist_ok=True)
                        print(f"Created directory: {zone_dir}")
                    except Exception as e:
                        print(f"Failed to create directory {zone_dir}: {e}")

except Exception as e:
    print(f"Error creating directories: {e}")
EOF
}

# Function to display startup information
display_startup_info() {
    local zones_info="$1"
    
    print_header "🚀 Starting All Drop Zones"
    print_header "═══════════════════════════"
    echo ""
    
    local zone_count=0
    while IFS='|' read -r name agent model color dirs; do
        if [[ "$name" == ZONE:* ]]; then
            zone_count=$((zone_count + 1))
            name=$(echo "$name" | cut -d':' -f2)
            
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
            
            printf "${BOLD}${color_code}$zone_count. $name${RESET}\n"\n
            printf "   ${YELLOW}Agent:${RESET} $agent ($model)\n"
            printf "   ${YELLOW}Directories:${RESET} $dirs\n"
            echo ""
        fi
    done <<< "$zones_info"
    
    print_status "All drop zones are now monitoring for file events..."
    print_status "Press Ctrl+C to stop all monitoring"
    echo ""
    print_header "💡 Usage Tips:"
    printf "${CYAN}• Drop files into any monitored directory to trigger processing${RESET}\n"\n
    printf "${CYAN}• Each zone will process files according to its configuration${RESET}\n"\n
    printf "${CYAN}• Monitor the console for real-time processing updates${RESET}\n"\n
    echo ""
}

# Function to run all drop zones
run_all_dropzones() {
    # Check prerequisites
    check_prerequisites
    
    # Get all drop zones
    local zones_info=$(get_all_dropzones)
    
    # Check for errors
    if [[ "$zones_info" == ERROR:* ]]; then
        local error_msg=$(echo "$zones_info" | cut -d':' -f2-)
        print_error "$error_msg"
        exit 1
    fi
    
    # Create directories
    create_all_directories
    
    # Display startup information
    display_startup_info "$zones_info"
    
    # Run the main script with all zones
    print_status "Starting monitoring with uv..."
    echo ""
    
    # Set up signal handling for graceful shutdown
    trap "graceful_shutdown" EXIT INT TERM
    
    # Run the main script
    uv run sfs_agentic_drop_zone.py
}

# Function for graceful shutdown
graceful_shutdown() {
    echo ""
    print_status "Shutting down all drop zones..."
    
    # Kill any background processes if needed
    jobs -p | xargs -r kill 2>/dev/null
    
    print_success "All drop zones stopped"
    exit 0
}

# Function to show zone summary
show_zone_summary() {
    print_header "📊 Drop Zone Summary"
    
    local zones_info=$(get_all_dropzones)
    
    if [[ "$zones_info" == ERROR:* ]]; then
        print_error "Failed to get drop zone information"
        return
    fi
    
    local total_zones=0
    local claude_zones=0
    local gemini_zones=0
    local codex_zones=0
    
    while IFS='|' read -r name agent model color dirs; do
        if [[ "$name" == ZONE:* ]]; then
            total_zones=$((total_zones + 1))
            
            case "$agent" in
                "claude_code") claude_zones=$((claude_zones + 1)) ;;
                "gemini_cli") gemini_zones=$((gemini_zones + 1)) ;;
                "codex_cli") codex_zones=$((codex_zones + 1)) ;;
            esac
        fi
    done <<< "$zones_info"
    
    printf "${CYAN}Total Drop Zones:${RESET} $total_zones\n"
    printf "${BLUE}Claude Code Zones:${RESET} $claude_zones\n"
    printf "${GREEN}Gemini CLI Zones:${RESET} $gemini_zones\n"
    printf "${MAGENTA}Codex CLI Zones:${RESET} $codex_zones\n"
    echo ""
}

# Function to check system resources
check_system_resources() {
    print_status "Checking system resources..."
    
    # Check available memory
    if command -v free >/dev/null 2>&1; then
        local available_mem=$(free -m | awk 'NR==2{printf "%.1f\n", $7/1024}')
        if (( $(echo "$available_mem < 1.0" | bc -l) )); then
            print_warning "Low available memory: ${available_mem}GB"
        else
            print_success "Available memory: ${available_mem}GB"
        fi
    fi
    
    # Check CPU load
    if command -v uptime >/dev/null 2>&1; then
        local load_avg=$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}' | sed 's/,//')
        print_status "Current load average: $load_avg"
    fi
    
    echo ""
}

# Main function
main() {
    # Check if drops.yaml exists
    if [ ! -f "drops.yaml" ]; then
        print_error "drops.yaml not found. Please run 'make install' first."
        exit 1
    fi
    
    # Show zone summary
    show_zone_summary
    
    # Check system resources
    check_system_resources
    
    # Run all drop zones
    run_all_dropzones
}

# Run main function
main "$@"