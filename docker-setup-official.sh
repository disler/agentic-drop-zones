#!/bin/bash

# Official Claude Code Container Setup Script
# This script builds and manages the container using official Claude installation

set -e

CONTAINER_NAME="agentic-dropzone-official"
IMAGE_NAME="agentic-dropzone:official"

# Colors for output
RED='\033[31m'
GREEN='\033[32m'
YELLOW='\033[33m'
CYAN='\033[36m'
BOLD='\033[1m'
RESET='\033[0m'

print_header() {
    printf "${BOLD}${CYAN}%s${RESET}\n" "$1"
}

print_success() {
    printf "${GREEN}✅ %s${RESET}\n" "$1"
}

print_error() {
    printf "${RED}❌ %s${RESET}\n" "$1"
}

print_status() {
    printf "${CYAN}ℹ️  %s${RESET}\n" "$1"
}

print_warning() {
    printf "${YELLOW}⚠️  %s${RESET}\n" "$1"
}

# Function to check prerequisites
check_prerequisites() {
    print_header "🔍 Checking Prerequisites"
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed"
        exit 1
    fi
    print_success "Docker is installed"
    
    # Check if Docker is running
    if ! docker info &> /dev/null; then
        print_error "Docker is not running"
        exit 1
    fi
    print_success "Docker is running"
    
    # Check Claude authentication
    if [ -d "$HOME/.claude" ]; then
        print_success "Claude authentication directory found"
        if [ -f "$HOME/.claude/.credentials.json" ]; then
            print_success "Claude credentials file found"
        else
            print_warning "Claude credentials file not found - may need to authenticate"
        fi
    else
        print_warning "Claude authentication directory not found"
    fi
    
    # Check required files
    if [ -f "sfs_agentic_drop_zone.py" ]; then
        print_success "Dropzone script found"
    else
        print_error "Dropzone script not found"
        exit 1
    fi
    
    if [ -f "drops.yaml" ]; then
        print_success "Configuration file found"
    else
        print_error "Configuration file not found"
        exit 1
    fi
}

# Function to check if container exists
check_container() {
    if docker ps -a --format "table {{.Names}}" | grep -q "^${CONTAINER_NAME}$"; then
        print_success "Container exists"
        return 0
    else
        print_error "Container does not exist"
        return 1
    fi
}

# Function to build the container
build_container() {
    print_header "🔨 Building container with official Claude installation..."
    
    print_status "Building container with official Claude installation..."
    docker build -f Dockerfile.official -t "$IMAGE_NAME" .
    
    if [ $? -eq 0 ]; then
        print_success "Container built successfully"
    else
        print_error "Container build failed"
        exit 1
    fi
}

# Function to start the container
start_container() {
    print_header "🚀 Starting container with official Claude CLI..."
    
    # Create necessary directories
    mkdir -p container_output container_logs host_dropzone_echo
    mkdir -p "/home/nic/Development/passive-income/ai-workforce/.dropzone" 2>/dev/null || true
    mkdir -p "/home/nic/Development/passive-income/ai-workforce" 2>/dev/null || true
    
    # Stop and remove existing container if it exists
    if check_container; then
        docker stop "$CONTAINER_NAME" 2>/dev/null || true
        docker rm "$CONTAINER_NAME" 2>/dev/null || true
    fi
    
    print_status "Starting container with proper authentication and volume mounts..."
    
    docker run -d \
        --name "$CONTAINER_NAME" \
        --memory="8g" \
        --cpus="6" \
        -v "$(pwd):/workspace" \
        -v "$HOME/.claude:/home/claudeuser/.claude:ro" \
        -v "/home/nic/Development/passive-income/ai-workforce/.dropzone:/home/nic/Development/passive-income/ai-workforce/.dropzone" \
        -e "ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}" \
        -e "TERM=dumb" \
        -e "CI=true" \
        "$IMAGE_NAME"
    
    if [ $? -eq 0 ]; then
        print_success "Container started successfully"
        print_status "Container ID: $(docker ps -q -f name=$CONTAINER_NAME)"
        echo ""
        print_header "📁 Drop Files Into:"
        printf "  - ${GREEN}host_dropzone_echo/${RESET} for echo processing\n"
        printf "  - ${GREEN}/home/nic/Development/passive-income/ai-workforce/.dropzone/${RESET} for AI workforce tasks\n"
        echo ""
        print_header "📊 Monitor With:"
        printf "  - ${GREEN}./docker-setup-official.sh logs${RESET} - Follow logs\n"
        printf "  - ${GREEN}./docker-setup-official.sh status${RESET} - Check status\n"
        printf "  - ${GREEN}./docker-setup-official.sh test${RESET} - Test functionality\n"
    else
        print_error "Failed to start container"
        exit 1
    fi
}

# Function to show container status
show_status() {
    print_header "📊 Container Status"
    
    if docker ps -f name=$CONTAINER_NAME | grep -q $CONTAINER_NAME; then
        print_success "Container is running"
        echo ""
        printf "${BOLD}${CYAN}Container Info:${RESET}\n"
        docker ps -f name=$CONTAINER_NAME --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
        echo ""
        printf "${BOLD}${CYAN}Resource Usage:${RESET}\n"
        docker stats --no-stream $CONTAINER_NAME
    else
        print_error "Container is not running"
    fi
}

# Function to show logs
show_logs() {
    print_header "📋 Container Logs"
    
    if docker ps -f name=$CONTAINER_NAME | grep -q $CONTAINER_NAME; then
        print_status "Following logs (Ctrl+C to exit)..."
        docker logs -f $CONTAINER_NAME
    else
        print_error "Container is not running"
    fi
}

# Function to test functionality
test_functionality() {
    print_header "🧪 Testing Container Functionality"
    
    if ! docker ps -f name=$CONTAINER_NAME | grep -q $CONTAINER_NAME; then
        print_error "Container is not running"
        exit 1
    fi
    
    print_status "Testing Claude CLI in container..."
    if docker exec $CONTAINER_NAME timeout 10s claude --version; then
        print_success "Claude CLI is working"
    else
        print_error "Claude CLI test failed"
    fi
    
    print_status "Creating test file..."
    echo "Test content for official Claude CLI - $(date)" > agentic_drop_zone/echo_zone/official-test.txt
    print_success "Test file created: agentic_drop_zone/echo_zone/official-test.txt"
    
    print_status "Waiting 5 seconds for processing..."
    sleep 5
    docker logs $CONTAINER_NAME --tail 20
}

# Function to stop container
stop_container() {
    print_header "🛑 Stopping Container"
    
    if docker stop $CONTAINER_NAME 2>/dev/null; then
        print_success "Container stopped"
        docker rm $CONTAINER_NAME 2>/dev/null || true
    else
        print_warning "Container was not running"
    fi
}

# Function to clean up
cleanup() {
    print_header "🧹 Cleaning Up"
    
    # Stop and remove container
    docker stop $CONTAINER_NAME 2>/dev/null || true
    docker rm $CONTAINER_NAME 2>/dev/null || true
    
    # Remove image
    docker rmi $IMAGE_NAME 2>/dev/null || true
    
    print_success "Cleanup completed"
}

# Main script logic
case "${1:-help}" in
    check)
        check_prerequisites
        ;;
    build)
        check_prerequisites
        build_container
        ;;
    run)
        start_container
        ;;
    start)
        if check_container; then
            docker stop "$CONTAINER_NAME" 2>/dev/null || true
            docker rm "$CONTAINER_NAME" 2>/dev/null || true
        fi
        build_container
        start_container
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs
        ;;
    test)
        test_functionality
        ;;
    stop)
        stop_container
        ;;
    clean)
        cleanup
        ;;
    help|*)
        print_header "🐳 Official Claude Code Container Management"
        echo ""
        printf "${BOLD}${CYAN}Usage:${RESET} $0 {command}\n"
        echo ""
        printf "${BOLD}${CYAN}Commands:${RESET}\n"
        printf "  ${GREEN}check${RESET}   - Check prerequisites\n"
        printf "  ${GREEN}build${RESET}   - Build the container\n"
        printf "  ${GREEN}run${RESET}     - Run the container\n"
        printf "  ${GREEN}start${RESET}   - Build and run (complete setup)\n"
        printf "  ${GREEN}status${RESET}  - Show container status\n"
        printf "  ${GREEN}logs${RESET}    - Follow container logs\n"
        printf "  ${GREEN}test${RESET}    - Test container functionality\n"
        printf "  ${GREEN}stop${RESET}    - Stop the container\n"
        printf "  ${GREEN}clean${RESET}   - Clean up containers and images\n"
        printf "  ${GREEN}help${RESET}    - Show this help\n"
        echo ""
        printf "${BOLD}${CYAN}Examples:${RESET}\n"
        printf "  $0 start    # Complete setup (build + run)\n"
        printf "  $0 test     # Test functionality\n"
        printf "  $0 logs     # Monitor processing\n"
        ;;
esac