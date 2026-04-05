#!/bin/bash

# Agentic Drop Zone - Docker Setup Script
# Handles Claude Code container setup with proper authentication

set -e

# Color definitions for professional output
RED='\033[31m'
GREEN='\033[32m'
YELLOW='\033[33m'
CYAN='\033[36m'
GRAY='\033[90m'
WHITE='\033[37m'
BOLD='\033[1m'
RESET='\033[0m'

# Professional output functions
print_status() {
    printf "${CYAN}ℹ️  %s${RESET}\n" "$1"
}

print_success() {
    printf "${GREEN}✅ %s${RESET}\n" "$1"
}

print_error() {
    printf "${RED}❌ %s${RESET}\n" "$1"
}

print_header() {
    printf "${BOLD}${CYAN}%s${RESET}\n" "$1"
}

print_section() {
    printf "${BOLD}${WHITE}%s${RESET}\n" "$1"
}

print_command() {
    printf "  ${GREEN}%s${RESET} ${YELLOW}%s${RESET} - ${GRAY}%s${RESET}\n" "$1" "$2" "$3"
}

# Check prerequisites
check_prerequisites() {
    print_header "🔍 Checking Prerequisites"
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    print_success "Docker found: $(docker --version)"
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    print_success "Docker Compose found"
    
    # Check Claude authentication
    if [ ! -d "$HOME/.claude" ]; then
        print_error "Claude authentication not found at $HOME/.claude"
        print_status "Please run 'claude' on your host system first to authenticate"
        exit 1
    fi
    print_success "Claude authentication found at $HOME/.claude"
    
    # Check required files
    local required_files=("sfs_agentic_drop_zone.py" "drops.yaml")
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            print_error "Required file not found: $file"
            exit 1
        fi
    done
    print_success "All required files found"
}

# Create necessary directories
create_directories() {
    print_header "📁 Creating Directories"
    
    local dirs=("agentic_drop_zone/echo_zone" "test_dropzone" "specs" "work" "processed")
    for dir in "${dirs[@]}"; do
        mkdir -p "$dir"
        print_success "Created directory: $dir"
    done
}

# Build Docker image
build_image() {
    print_header "🏗️  Building Docker Image"
    
    local dockerfile="${1:-Dockerfile.alpine}"
    print_status "Using Dockerfile: $dockerfile"
    
    if [ ! -f "$dockerfile" ]; then
        print_error "Dockerfile not found: $dockerfile"
        exit 1
    fi
    
    print_status "Building image with native Claude Code installation..."
    docker build -f "$dockerfile" -t agentic-dropzone:latest . || {
        print_error "Docker build failed"
        exit 1
    }
    
    print_success "Docker image built successfully"
}

# Run container with proper authentication
run_container() {
    print_header "🚀 Running Container"
    
    # Stop existing container if running
    if docker ps -q -f name=agentic-dropzone-claude &> /dev/null; then
        print_status "Stopping existing container..."
        docker stop agentic-dropzone-claude &> /dev/null || true
        docker rm agentic-dropzone-claude &> /dev/null || true
    fi
    
    print_status "Starting container with Claude authentication..."
    docker run -d \
        --name agentic-dropzone-claude \
        --restart unless-stopped \
        -v "$HOME/.claude:/home/claudeuser/.claude:rw" \
        -v "$(pwd)/agentic_drop_zone:/workspace/agentic_drop_zone:rw" \
        -v "$(pwd)/test_dropzone:/workspace/test_dropzone:rw" \
        -v "$(pwd)/specs:/workspace/specs:rw" \
        -v "$(pwd)/work:/workspace/work:rw" \
        -v "$(pwd)/processed:/workspace/processed:rw" \
        -v "$(pwd)/drops.yaml:/workspace/drops.yaml:ro" \
        -v "$(pwd)/.env:/workspace/.env:ro" \
        -e CLAUDE_CONFIG_DIR=/home/claudeuser/.claude \
        -e PYTHONUNBUFFERED=1 \
        agentic-dropzone:latest || {
        print_error "Failed to start container"
        exit 1
    }
    
    print_success "Container started successfully"
}

# Run with Docker Compose
run_compose() {
    print_header "🐳 Running with Docker Compose"
    
    if [ ! -f "docker-compose.claude.yml" ]; then
        print_error "docker-compose.claude.yml not found"
        exit 1
    fi
    
    print_status "Starting services with Docker Compose..."
    docker-compose -f docker-compose.claude.yml up -d || {
        print_error "Docker Compose failed to start services"
        exit 1
    }
    
    print_success "Services started with Docker Compose"
}

# Show container logs
show_logs() {
    print_header "📋 Container Logs"
    
    if [ "$1" = "compose" ]; then
        docker-compose -f docker-compose.claude.yml logs -f agentic-dropzone
    else
        docker logs -f agentic-dropzone-claude
    fi
}

# Test container functionality
test_container() {
    print_header "🧪 Testing Container"
    
    local container_name="agentic-dropzone-claude"
    
    # Check if container is running
    if ! docker ps -q -f name="$container_name" &> /dev/null; then
        print_error "Container $container_name is not running"
        exit 1
    fi
    
    # Test Claude CLI
    print_status "Testing Claude CLI..."
    if docker exec "$container_name" claude --help &> /dev/null; then
        print_success "Claude CLI is working"
    else
        print_error "Claude CLI test failed"
        exit 1
    fi
    
    # Test Python environment
    print_status "Testing Python environment..."
    if docker exec "$container_name" python3 -c "import pydantic, watchdog, rich; print('Python dependencies OK')" &> /dev/null; then
        print_success "Python environment is working"
    else
        print_error "Python environment test failed"
        exit 1
    fi
    
    # Test file system
    print_status "Testing file system..."
    if docker exec "$container_name" ls -la /workspace &> /dev/null; then
        print_success "File system is accessible"
    else
        print_error "File system test failed"
        exit 1
    fi
    
    print_success "All tests passed!"
}

# Clean up containers and images
cleanup() {
    print_header "🧹 Cleaning Up"
    
    # Stop and remove containers
    print_status "Stopping containers..."
    docker stop agentic-dropzone-claude &> /dev/null || true
    docker rm agentic-dropzone-claude &> /dev/null || true
    
    # Stop compose services
    if [ -f "docker-compose.claude.yml" ]; then
        docker-compose -f docker-compose.claude.yml down &> /dev/null || true
    fi
    
    # Remove images if requested
    if [ "$1" = "--images" ]; then
        print_status "Removing images..."
        docker rmi agentic-dropzone:latest &> /dev/null || true
    fi
    
    print_success "Cleanup completed"
}

# Show help
show_help() {
    print_header "Agentic Drop Zone - Docker Setup"
    echo
    print_section "Commands:"
    print_command "check" "" "Check prerequisites and environment"
    print_command "build" "[dockerfile]" "Build Docker image (default: Dockerfile.alpine)"
    print_command "run" "" "Run container with Docker"
    print_command "compose" "" "Run with Docker Compose"
    print_command "logs" "[compose]" "Show container logs"
    print_command "test" "" "Test container functionality"
    print_command "cleanup" "[--images]" "Clean up containers and optionally images"
    print_command "help" "" "Show this help message"
    echo
    print_section "Examples:"
    printf "  ${GRAY}# Full setup and run${RESET}\n"
    printf "  ${GREEN}./docker-setup.sh check && ./docker-setup.sh build && ./docker-setup.sh run${RESET}\n"
    echo
    printf "  ${GRAY}# Use Docker Compose${RESET}\n"
    printf "  ${GREEN}./docker-setup.sh compose${RESET}\n"
    echo
    printf "  ${GRAY}# Test and monitor${RESET}\n"
    printf "  ${GREEN}./docker-setup.sh test && ./docker-setup.sh logs${RESET}\n"
    echo
}

# Main script logic
main() {
    case "${1:-help}" in
        "check")
            check_prerequisites
            ;;
        "build")
            check_prerequisites
            create_directories
            build_image "$2"
            ;;
        "run")
            check_prerequisites
            create_directories
            run_container
            ;;
        "compose")
            check_prerequisites
            create_directories
            run_compose
            ;;
        "logs")
            show_logs "$2"
            ;;
        "test")
            test_container
            ;;
        "cleanup")
            cleanup "$2"
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# Run main function with all arguments
main "$@"