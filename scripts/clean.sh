#!/bin/bash

# Agentic Drop Zone Clean Script
# Cleans up temporary files and directories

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

# Function to clean temporary files
clean_temp_files() {
    print_status "Cleaning temporary files..."
    
    local cleaned=0
    
    # Clean temporary drops config files
    for file in temp_drops_*.yaml; do
        if [ -f "$file" ]; then
            rm -f "$file"
            print_success "Removed: $file"
            cleaned=$((cleaned + 1))
        fi
    done
    
    # Clean temporary runner files
    for file in temp_runner*.py; do
        if [ -f "$file" ]; then
            rm -f "$file"
            print_success "Removed: $file"
            cleaned=$((cleaned + 1))
        fi
    done
    
    # Clean Python cache files
    find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null
    find . -name "*.pyc" -delete 2>/dev/null
    find . -name "*.pyo" -delete 2>/dev/null
    
    if [ $cleaned -eq 0 ]; then
        print_status "No temporary files found to clean"
    else
        print_success "Cleaned $cleaned temporary files"
    fi
}

# Function to clean backup files
clean_backup_files() {
    print_status "Cleaning backup files..."
    
    local cleaned=0
    
    # Clean drops.yaml backup files older than 7 days
    find . -name "drops.yaml.backup.*" -type f -mtime +7 -delete 2>/dev/null
    
    # Count remaining backup files
    local backup_count=$(find . -name "drops.yaml.backup.*" -type f 2>/dev/null | wc -l)
    
    if [ $backup_count -gt 0 ]; then
        print_status "Keeping $backup_count recent backup files (less than 7 days old)"
    else
        print_status "No backup files found"
    fi
}

# Function to clean log files
clean_log_files() {
    print_status "Cleaning log files..."
    
    local cleaned=0
    
    # Clean any log files that might be created
    for pattern in "*.log" "logs/*.log" "*.out" "*.err"; do
        for file in $pattern; do
            if [ -f "$file" ]; then
                rm -f "$file"
                print_success "Removed: $file"
                cleaned=$((cleaned + 1))
            fi
        done
    done
    
    if [ $cleaned -eq 0 ]; then
        print_status "No log files found to clean"
    else
        print_success "Cleaned $cleaned log files"
    fi
}

# Function to clean empty directories
clean_empty_directories() {
    print_status "Cleaning empty directories..."
    
    local cleaned=0
    
    # Find and remove empty directories in agentic_drop_zone
    if [ -d "agentic_drop_zone" ]; then
        find agentic_drop_zone -type d -empty -delete 2>/dev/null
        cleaned=$?
        
        if [ $cleaned -eq 0 ]; then
            print_success "Removed empty directories"
        fi
    fi
    
    print_status "Empty directory cleanup completed"
}

# Function to show disk usage
show_disk_usage() {
    print_header "💾 Disk Usage Information"
    
    if command -v du >/dev/null 2>&1; then
        printf "${CYAN}Project directory size:${RESET}\n"\n
        du -sh . 2>/dev/null | awk '{print "  " $1}'
        
        echo ""
        printf "${CYAN}Largest directories:${RESET}\n"\n
        du -sh */ 2>/dev/null | sort -hr | head -5 | awk '{print "  " $1 " " $2}'
        
        echo ""
        printf "${CYAN}Drop zone directories:${RESET}\n"\n
        if [ -d "agentic_drop_zone" ]; then
            du -sh agentic_drop_zone/*/ 2>/dev/null | awk '{print "  " $1 " " $2}' || echo "  No drop zone directories found"
        else
            echo "  agentic_drop_zone directory not found"
        fi
    else
        print_warning "du command not available, cannot show disk usage"
    fi
}

# Function to clean with user confirmation
interactive_clean() {
    print_header "🧹 Interactive Cleanup"
    print_header "═══════════════════════"
    echo ""
    
    printf "${YELLOW}This will clean:${RESET}\n"\n
    echo "  • Temporary files (temp_*.yaml, temp_*.py)"
    echo "  • Python cache files (__pycache__, *.pyc, *.pyo)"
    echo "  • Old backup files (older than 7 days)"
    echo "  • Log files (*.log, *.out, *.err)"
    echo "  • Empty directories"
    echo ""
    
    read -p "Proceed with cleanup? (y/N): " confirm
    
    if [[ "$confirm" =~ ^[Yy]$ ]]; then
        return 0
    else
        print_status "Cleanup cancelled"
        return 1
    fi
}

# Function to show cleanup summary
show_cleanup_summary() {
    print_header "✨ Cleanup Summary"
    
    printf "${GREEN}Cleanup completed successfully!${RESET}\n"\n
    echo ""
    
    # Show current state
    local temp_files=$(find . -name "temp_*" -type f 2>/dev/null | wc -l)
    local backup_files=$(find . -name "*.backup.*" -type f 2>/dev/null | wc -l)
    local cache_dirs=$(find . -name "__pycache__" -type d 2>/dev/null | wc -l)
    
    printf "${CYAN}Current state:${RESET}\n"\n
    echo "  • Temporary files: $temp_files"
    echo "  • Backup files: $backup_files"
    echo "  • Python cache directories: $cache_dirs"
    echo ""
    
    show_disk_usage
}

# Main function
main() {
    local force_clean=false
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -f|--force)
                force_clean=true
                shift
                ;;
            -h|--help)
                echo "Usage: $0 [OPTIONS]"
                echo ""
                echo "Options:"
                echo "  -f, --force    Force cleanup without confirmation"
                echo "  -h, --help     Show this help message"
                echo ""
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                exit 1
                ;;
        esac
    done
    
    print_header "🧹 Agentic Drop Zone Cleanup"
    print_header "═══════════════════════════════"
    echo ""
    
    # Show current disk usage
    show_disk_usage
    echo ""
    
    # Get confirmation unless forced
    if [ "$force_clean" = false ]; then
        if ! interactive_clean; then
            exit 0
        fi
        echo ""
    fi
    
    # Perform cleanup
    clean_temp_files
    echo ""
    
    clean_backup_files
    echo ""
    
    clean_log_files
    echo ""
    
    clean_empty_directories
    echo ""
    
    # Show summary
    show_cleanup_summary
}

# Run main function
main "$@"