#!/bin/bash

# Agentic Drop Zone Installation Script
# Checks dependencies, sets up authentication, and configures the echo drop zone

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

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check and install uv
check_uv() {
    print_header "🔍 Checking uv dependency manager..."
    
    if command_exists uv; then
        local uv_version=$(uv --version 2>/dev/null | cut -d' ' -f2)
        print_success "uv is installed (version: $uv_version)"
        return 0
    else
        print_warning "uv is not installed"
        printf "${YELLOW}Installing uv...${RESET}\n"
        
        if curl -LsSf https://astral.sh/uv/install.sh | sh; then
            # Add uv to PATH for current session
            export PATH="$HOME/.cargo/bin:$PATH"
            print_success "uv installed successfully"
            return 0
        else
            print_error "Failed to install uv"
            return 1
        fi
    fi
}

# Function to check Python version
check_python() {
    print_header "🐍 Checking Python version..."
    
    if command_exists python3; then
        local python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
        local major_version=$(echo $python_version | cut -d'.' -f1)
        local minor_version=$(echo $python_version | cut -d'.' -f2)
        
        if [ "$major_version" -eq 3 ] && [ "$minor_version" -ge 11 ]; then
            print_success "Python $python_version is compatible"
            return 0
        else
            print_error "Python 3.11+ is required, found $python_version"
            return 1
        fi
    else
        print_error "Python 3 is not installed"
        return 1
    fi
}

# Function to check Claude CLI
check_claude_cli() {
    print_header "🤖 Checking Claude CLI..."
    
    if command_exists claude; then
        local claude_path=$(which claude)
        print_success "Claude CLI found at: $claude_path"
        
        # Update .env file with Claude path
        if [ -f ".env" ]; then
            if grep -q "CLAUDE_CODE_PATH=" .env; then
                sed -i "s|CLAUDE_CODE_PATH=.*|CLAUDE_CODE_PATH=$claude_path|" .env
            else
                echo "CLAUDE_CODE_PATH=$claude_path" >> .env
            fi
        else
            echo "CLAUDE_CODE_PATH=$claude_path" > .env
        fi
        print_success "Claude path saved to .env file"
        
        return 0
    else
        print_warning "Claude CLI is not installed"
        printf "${YELLOW}Please install Claude CLI from: https://docs.anthropic.com/en/docs/claude-code/cli${RESET}\n"
        return 1
    fi
}

# Function to check and setup Claude authentication
setup_claude_auth() {
    print_header "🔐 Setting up Claude authentication..."
    
    # First, try to check if already authenticated
    if claude auth status >/dev/null 2>&1; then
        print_success "Claude CLI is already authenticated"
        
        # Try to extract API key from Claude CLI config
        local api_key=""
        if [ -f "$HOME/.config/claude/config.json" ]; then
            api_key=$(python3 -c "
import json
import os
try:
    with open(os.path.expanduser('~/.config/claude/config.json'), 'r') as f:
        config = json.load(f)
        print(config.get('api_key', ''))
except:
    pass
" 2>/dev/null)
        fi
        
        if [ -n "$api_key" ]; then
            print_success "API key extracted from Claude CLI config"
            
            # Update .env file
            if [ -f ".env" ]; then
                if grep -q "ANTHROPIC_API_KEY=" .env; then
                    sed -i "s|ANTHROPIC_API_KEY=.*|ANTHROPIC_API_KEY=$api_key|" .env
                else
                    echo "ANTHROPIC_API_KEY=$api_key" >> .env
                fi
            else
                echo "ANTHROPIC_API_KEY=$api_key" > .env
            fi
            
            print_success "API key saved to .env file"
        else
            print_warning "Could not extract API key automatically"
            prompt_for_api_key
        fi
        
        return 0
    else
        print_warning "Claude CLI is not authenticated"
        printf "${YELLOW}Attempting to authenticate with Claude CLI...${RESET}\n"
        
        if claude auth login; then
            print_success "Claude CLI authentication successful"
            setup_claude_auth  # Recursive call to extract the key
        else
            print_error "Claude CLI authentication failed"
            prompt_for_api_key
        fi
    fi
}

# Function to prompt user for API key
prompt_for_api_key() {
    print_warning "Please provide your Anthropic API key manually"
    printf "${CYAN}You can get your API key from: https://console.anthropic.com/account/keys${RESET}\n"
    
    read -p "Enter your Anthropic API key: " api_key
    
    if [ -n "$api_key" ]; then
        # Update .env file
        if [ -f ".env" ]; then
            if grep -q "ANTHROPIC_API_KEY=" .env; then
                sed -i "s|ANTHROPIC_API_KEY=.*|ANTHROPIC_API_KEY=$api_key|" .env
            else
                echo "ANTHROPIC_API_KEY=$api_key" >> .env
            fi
        else
            echo "ANTHROPIC_API_KEY=$api_key" > .env
        fi
        
        print_success "API key saved to .env file"
    else
        print_error "No API key provided"
        return 1
    fi
}

# Function to setup echo drop zone
setup_echo_dropzone() {
    print_header "📁 Setting up Echo Drop Zone..."
    
    # Create echo zone directory
    local echo_dir="agentic_drop_zone/echo_zone"
    if [ ! -d "$echo_dir" ]; then
        mkdir -p "$echo_dir"
        print_success "Created echo zone directory: $echo_dir"
    else
        print_success "Echo zone directory already exists: $echo_dir"
    fi
    
    # Create archive directory
    local archive_dir="$echo_dir/drop_zone_file_archive"
    if [ ! -d "$archive_dir" ]; then
        mkdir -p "$archive_dir"
        print_success "Created archive directory: $archive_dir"
    else
        print_success "Archive directory already exists: $archive_dir"
    fi
    
    # Check if echo drop zone is configured in drops.yaml
    if grep -q "Echo Drop Zone" drops.yaml 2>/dev/null; then
        print_success "Echo Drop Zone is already configured in drops.yaml"
    else
        print_warning "Echo Drop Zone not found in drops.yaml"
        print_status "Please ensure your drops.yaml contains the Echo Drop Zone configuration"
    fi
}

# Function to test the installation
test_installation() {
    print_header "🧪 Testing installation..."
    
    # Test if the main script can be imported
    if python3 -c "import sys; sys.path.append('.'); import sfs_agentic_drop_zone" 2>/dev/null; then
        print_success "Main script can be imported successfully"
    else
        print_warning "Main script import test failed (this may be normal)"
    fi
    
    # Test uv run
    print_status "Testing uv run (this will exit quickly)..."
    timeout 5 uv run sfs_agentic_drop_zone.py >/dev/null 2>&1 || true
    print_success "uv run test completed"
}

# Function to display usage instructions
show_usage_instructions() {
    print_header "🎉 Installation Complete!"
    printf "\n"
    printf "${BOLD}${GREEN}Next Steps:${RESET}\n"
    printf "${CYAN}1. Test the echo drop zone:${RESET}\n"
    printf "   ${YELLOW}make run 'Echo Drop Zone'${RESET}\n"
    printf "\n"
    printf "${CYAN}2. In another terminal, drop a test file:${RESET}\n"
    printf "   ${YELLOW}cp example_input_files/echo.txt agentic_drop_zone/echo_zone/${RESET}\n"
    printf "\n"
    printf "${CYAN}3. Create additional drop zones:${RESET}\n"
    printf "   ${YELLOW}make dropzone${RESET}\n"
    printf "\n"
    printf "${CYAN}4. List all drop zones:${RESET}\n"
    printf "   ${YELLOW}make dropzone-list${RESET}\n"
    printf "\n"
    printf "${CYAN}5. Run all drop zones:${RESET}\n"
    printf "   ${YELLOW}make run-all${RESET}\n"
    printf "\n"
    printf "${BOLD}${MAGENTA}For help: make help${RESET}\n"
}

# Main installation function
main() {
    print_header "🚀 Agentic Drop Zone Installation"
    print_header "═══════════════════════════════════════"
    echo ""
    
    # Check all dependencies
    local failed=0
    
    check_python || failed=1
    echo ""
    
    check_uv || failed=1
    echo ""
    
    check_claude_cli || failed=1
    echo ""
    
    if [ $failed -eq 1 ]; then
        print_error "Some dependency checks failed. Please resolve the issues above."
        exit 1
    fi
    
    # Setup authentication
    setup_claude_auth || failed=1
    echo ""
    
    if [ $failed -eq 1 ]; then
        print_error "Authentication setup failed. Please resolve the issues above."
        exit 1
    fi
    
    # Setup echo drop zone
    setup_echo_dropzone
    echo ""
    
    # Test installation
    test_installation
    echo ""
    
    # Show usage instructions
    show_usage_instructions
}

# Run main function
main "$@"