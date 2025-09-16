#!/bin/bash

# Agentic Drop Zone Creation Script
# Interactive script to create new drop zones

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

# Function to validate YAML syntax
validate_yaml() {
    python3 -c "
import yaml
import sys
try:
    with open('drops.yaml', 'r') as f:
        yaml.safe_load(f)
    sys.exit(0)
except Exception as e:
    print(f'YAML validation error: {e}')
    sys.exit(1)
" 2>/dev/null
}

# Function to backup drops.yaml
backup_config() {
    if [ -f "drops.yaml" ]; then
        cp drops.yaml "drops.yaml.backup.$(date +%Y%m%d_%H%M%S)"
        print_status "Created backup of drops.yaml"
    fi
}

# Function to get user input with default value
get_input() {
    local prompt="$1"
    local default="$2"
    local value
    
    if [ -n "$default" ]; then
        read -p "$prompt [$default]: " value
        echo "${value:-$default}"
    else
        read -p "$prompt: " value
        echo "$value"
    fi
}

# Function to get multi-value input (comma-separated)
get_multi_input() {
    local prompt="$1"
    local default="$2"
    local value
    
    if [ -n "$default" ]; then
        read -p "$prompt (comma-separated) [$default]: " value
        echo "${value:-$default}"
    else
        read -p "$prompt (comma-separated): " value
        echo "$value"
    fi
}

# Function to select from options
select_option() {
    local prompt="$1"
    shift
    local options=("$@")
    
    printf "${CYAN}$prompt${RESET}\n"\n
    for i in "${!options[@]}"; do
        echo "  $((i+1)). ${options[i]}"
    done
    
    while true; do
        read -p "Select option (1-${#options[@]}): " choice
        if [[ "$choice" =~ ^[0-9]+$ ]] && [ "$choice" -ge 1 ] && [ "$choice" -le "${#options[@]}" ]; then
            echo "${options[$((choice-1))]}"
            return
        else
            print_error "Invalid selection. Please choose 1-${#options[@]}"
        fi
    done
}

# Function to list available prompt files
list_prompt_files() {
    printf "${CYAN}Available prompt files:${RESET}\n"\n
    local prompts=($(find .claude/commands -name "*.md" 2>/dev/null | sort))
    
    if [ ${#prompts[@]} -eq 0 ]; then
        echo "  No prompt files found in .claude/commands/"
        return 1
    fi
    
    for i in "${!prompts[@]}"; do
        local basename=$(basename "${prompts[i]}" .md)
        echo "  $((i+1)). ${prompts[i]} ($basename)"
    done
    
    while true; do
        read -p "Select prompt file (1-${#prompts[@]}) or enter custom path: " choice
        
        if [[ "$choice" =~ ^[0-9]+$ ]] && [ "$choice" -ge 1 ] && [ "$choice" -le "${#prompts[@]}" ]; then
            echo "${prompts[$((choice-1))]}"
            return 0
        elif [ -f "$choice" ]; then
            echo "$choice"
            return 0
        else
            print_error "Invalid selection or file not found. Please try again."
        fi
    done
}

# Function to create the drop zone configuration
create_dropzone() {
    print_header "📁 Creating New Drop Zone"
    print_header "═══════════════════════════"
    echo ""
    
    # Get drop zone name
    local name
    while true; do
        name=$(get_input "Drop zone name" "")
        if [ -n "$name" ]; then
            # Check if name already exists
            if grep -q "name: \"$name\"" drops.yaml 2>/dev/null; then
                print_error "Drop zone '$name' already exists"
                continue
            fi
            break
        else
            print_error "Name cannot be empty"
        fi
    done
    
    # Get file patterns
    local patterns=$(get_multi_input "File patterns to watch" "*.txt")
    
    # Get reusable prompt
    echo ""
    local prompt_file=$(list_prompt_files)
    if [ $? -ne 0 ]; then
        prompt_file=$(get_input "Prompt file path" ".claude/commands/echo.md")
    fi
    
    # Get zone directory (default to current working directory)
    local current_dir=$(basename "$(pwd)")
    local zone_dir=$(get_input "Zone directory" "agentic_drop_zone/${current_dir}_zone")
    
    # Get events
    echo ""
    local events=$(select_option "Select events to monitor:" "created" "modified" "created,modified" "created,modified,deleted" "created,modified,deleted,moved")
    
    # Get agent type
    echo ""
    local agent=$(select_option "Select agent type:" "claude_code" "gemini_cli" "codex_cli")
    
    # Get model based on agent
    local model
    case "$agent" in
        "claude_code")
            model=$(select_option "Select Claude model:" "sonnet" "opus" "haiku")
            ;;
        "gemini_cli")
            model=$(select_option "Select Gemini model:" "gemini-2.5-pro" "gemini-2.5-flash")
            ;;
        "codex_cli")
            model="gpt-4"
            print_warning "Codex CLI is not yet implemented"
            ;;
    esac
    
    # Get color
    echo ""
    local color=$(select_option "Select color for console output:" "cyan" "red" "green" "blue" "yellow" "magenta")
    
    # Get MCP server option
    echo ""
    local use_mcp
    read -p "Use MCP servers? (y/N): " use_mcp
    local mcp_line=""
    if [[ "$use_mcp" =~ ^[Yy]$ ]]; then
        mcp_line="    mcp_server_file: \".mcp.json\""
    else
        mcp_line="    # mcp_server_file: \".mcp.json\" # Uncomment to use MCP servers"
    fi
    
    # Get auto-create directory option
    echo ""
    local auto_create
    read -p "Auto-create zone directory if it doesn't exist? (Y/n): " auto_create
    local create_dir="true"
    if [[ "$auto_create" =~ ^[Nn]$ ]]; then
        create_dir="false"
    fi
    
    # Convert comma-separated values to YAML arrays
    local patterns_yaml=$(echo "$patterns" | sed 's/,/", "/g' | sed 's/^/["/' | sed 's/$/"]/')
    local events_yaml=$(echo "$events" | sed 's/,/", "/g' | sed 's/^/["/' | sed 's/$/"]/')
    local zone_dirs_yaml="[\"$zone_dir\"]"
    
    # Create backup
    backup_config
    
    # Generate YAML configuration
    local config="
  - name: \"$name\"
    file_patterns: $patterns_yaml
    reusable_prompt: \"$prompt_file\"
    zone_dirs: $zone_dirs_yaml
    events: $events_yaml
    agent: \"$agent\"
    model: \"$model\"
    color: \"$color\"
$mcp_line
    create_zone_dir_if_not_exists: $create_dir"
    
    # Add to drops.yaml
    if [ -f "drops.yaml" ]; then
        # Add to existing file
        echo "$config" >> drops.yaml
    else
        # Create new file
        echo "drop_zones:$config" > drops.yaml
    fi
    
    # Validate YAML
    if validate_yaml; then
        print_success "Drop zone '$name' created successfully"
        
        # Create directory if requested
        if [ "$create_dir" = "true" ] && [ ! -d "$zone_dir" ]; then
            mkdir -p "$zone_dir"
            print_success "Created directory: $zone_dir"
        fi
        
        echo ""
        print_header "📋 Drop Zone Summary:"
        printf "${CYAN}Name:${RESET} $name\n"
        printf "${CYAN}Directory:${RESET} $zone_dir\n"
        printf "${CYAN}Patterns:${RESET} $patterns\n"
        printf "${CYAN}Events:${RESET} $events\n"
        printf "${CYAN}Agent:${RESET} $agent ($model)\n"
        printf "${CYAN}Color:${RESET} $color\n"
        echo ""
        printf "${BOLD}${GREEN}To run this drop zone:${RESET}\n"\n
        printf "${YELLOW}make run '$name'${RESET}\n"\n
        
    else
        print_error "YAML validation failed. Restoring backup."
        if [ -f "drops.yaml.backup.$(date +%Y%m%d_%H%M%S)" ]; then
            mv drops.yaml.backup.* drops.yaml
        fi
        exit 1
    fi
}

# Main function
main() {
    # Check if drops.yaml exists
    if [ ! -f "drops.yaml" ]; then
        print_error "drops.yaml not found. Please run 'make install' first."
        exit 1
    fi
    
    create_dropzone
}

# Run main function
main "$@"