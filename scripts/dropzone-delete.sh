#!/bin/bash

# Agentic Drop Zone Delete Script
# Interactive script to delete drop zones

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

# Function to backup drops.yaml
backup_config() {
    if [ -f "drops.yaml" ]; then
        cp drops.yaml "drops.yaml.backup.$(date +%Y%m%d_%H%M%S)"
        print_status "Created backup of drops.yaml"
    fi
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

# Function to list and select drop zone for deletion
select_dropzone_to_delete() {
    print_header "🗑️  Select Drop Zone to Delete"
    print_header "═══════════════════════════════"
    echo ""
    
    # Get drop zones using Python
    local zones_info=$(python3 << 'EOF'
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
    
    for i, zone in enumerate(zones):
        name = zone.get('name', 'Unnamed')
        agent = zone.get('agent', 'unknown')
        zone_dirs = zone.get('zone_dirs', [])
        dirs_str = ', '.join(zone_dirs) if zone_dirs else 'No directories'
        print(f"{i}|{name}|{agent}|{dirs_str}")

except Exception as e:
    print(f"ERROR:{e}")
    sys.exit(1)
EOF
)
    
    # Check for errors
    if [[ "$zones_info" == ERROR:* ]]; then
        local error_msg=$(echo "$zones_info" | cut -d':' -f2-)
        print_error "$error_msg"
        exit 1
    fi
    
    # Parse zones info
    local zones=()
    local zone_names=()
    local zone_agents=()
    local zone_dirs=()
    
    while IFS='|' read -r index name agent dirs; do
        zones+=("$index")
        zone_names+=("$name")
        zone_agents+=("$agent")
        zone_dirs+=("$dirs")
    done <<< "$zones_info"
    
    # Display zones
    for i in "${!zone_names[@]}"; do
        local color_code=""
        case "${zone_agents[i]}" in
            "claude_code") color_code="${BLUE}" ;;
            "gemini_cli") color_code="${GREEN}" ;;
            "codex_cli") color_code="${MAGENTA}" ;;
            *) color_code="${CYAN}" ;;
        esac
        
        printf "${BOLD}$((i+1)). ${color_code}${zone_names[i]}${RESET}\n"\n
        printf "   ${YELLOW}Agent:${RESET} ${zone_agents[i]}\n"
        printf "   ${YELLOW}Directories:${RESET} ${zone_dirs[i]}\n"
        echo ""
    done
    
    # Get user selection
    while true; do
        read -p "Select drop zone to delete (1-${#zone_names[@]}) or 'q' to quit: " choice
        
        if [ "$choice" = "q" ] || [ "$choice" = "Q" ]; then
            print_status "Operation cancelled"
            exit 0
        fi
        
        if [[ "$choice" =~ ^[0-9]+$ ]] && [ "$choice" -ge 1 ] && [ "$choice" -le "${#zone_names[@]}" ]; then
            local selected_index=$((choice-1))
            local selected_name="${zone_names[selected_index]}"
            local selected_dirs="${zone_dirs[selected_index]}"
            
            # Confirm deletion
            echo ""
            print_warning "You are about to delete:"
            printf "${RED}Name:${RESET} $selected_name\n"
            printf "${RED}Directories:${RESET} $selected_dirs\n"
            echo ""
            
            read -p "Are you sure you want to delete this drop zone? (type 'DELETE' to confirm): " confirmation
            
            if [ "$confirmation" = "DELETE" ]; then
                delete_dropzone "$selected_name"
                return
            else
                print_status "Deletion cancelled"
                exit 0
            fi
        else
            print_error "Invalid selection. Please choose 1-${#zone_names[@]} or 'q' to quit"
        fi
    done
}

# Function to delete the selected drop zone
delete_dropzone() {
    local zone_name="$1"
    
    print_status "Deleting drop zone: $zone_name"
    
    # Create backup
    backup_config
    
    # Delete using Python
    python3 << EOF
import yaml
import sys

try:
    with open('drops.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'drop_zones' not in config:
        print("ERROR: No drop zones configured")
        sys.exit(1)
    
    original_count = len(config['drop_zones'])
    
    # Filter out the zone to delete
    config['drop_zones'] = [zone for zone in config['drop_zones'] 
                           if zone.get('name') != '$zone_name']
    
    new_count = len(config['drop_zones'])
    
    if original_count == new_count:
        print("ERROR: Drop zone '$zone_name' not found")
        sys.exit(1)
    
    # Write back to file
    with open('drops.yaml', 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    
    print("SUCCESS: Drop zone deleted")

except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
EOF
    
    local result=$?
    
    if [ $result -eq 0 ]; then
        # Validate YAML
        if validate_yaml; then
            print_success "Drop zone '$zone_name' deleted successfully"
            
            # Ask about directory cleanup
            echo ""
            read -p "Do you want to delete the associated directories? (y/N): " delete_dirs
            
            if [[ "$delete_dirs" =~ ^[Yy]$ ]]; then
                cleanup_directories "$zone_name"
            else
                print_status "Directories preserved"
            fi
        else
            print_error "YAML validation failed. Restoring backup."
            restore_backup
            exit 1
        fi
    else
        print_error "Failed to delete drop zone"
        restore_backup
        exit 1
    fi
}

# Function to cleanup directories
cleanup_directories() {
    local zone_name="$1"
    
    print_status "Checking for directories to clean up..."
    
    # This is a simple implementation - in a real scenario, you'd want to
    # extract the actual directories from the backup before deletion
    local common_patterns=(
        "agentic_drop_zone/*_zone"
        "agentic_drop_zone/${zone_name// /_}_zone"
        "agentic_drop_zone/$(echo "$zone_name" | tr '[:upper:]' '[:lower:]' | tr ' ' '_')_zone"
    )
    
    local found_dirs=()
    
    for pattern in "${common_patterns[@]}"; do
        for dir in $pattern; do
            if [ -d "$dir" ]; then
                found_dirs+=("$dir")
            fi
        done
    done
    
    if [ ${#found_dirs[@]} -eq 0 ]; then
        print_status "No directories found to clean up"
        return
    fi
    
    echo ""
    print_warning "Found directories that might be related:"
    for dir in "${found_dirs[@]}"; do
        echo "  - $dir"
    done
    
    echo ""
    read -p "Delete these directories? (y/N): " confirm_delete
    
    if [[ "$confirm_delete" =~ ^[Yy]$ ]]; then
        for dir in "${found_dirs[@]}"; do
            if rm -rf "$dir"; then
                print_success "Deleted directory: $dir"
            else
                print_error "Failed to delete directory: $dir"
            fi
        done
    else
        print_status "Directories preserved"
    fi
}

# Function to restore backup
restore_backup() {
    local backup_file=$(ls -t drops.yaml.backup.* 2>/dev/null | head -1)
    if [ -n "$backup_file" ]; then
        mv "$backup_file" drops.yaml
        print_status "Configuration restored from backup"
    fi
}

# Main function
main() {
    # Check if drops.yaml exists
    if [ ! -f "drops.yaml" ]; then
        print_error "drops.yaml not found. Please run 'make install' first."
        exit 1
    fi
    
    select_dropzone_to_delete
}

# Run main function
main "$@"