#!/bin/bash

# Agentic Drop Zone - Production Container Runner
# This script runs the production-ready containerized dropzone

set -e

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

print_header "🚀 Agentic Drop Zone - Production Container"

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if production image exists
if ! docker image inspect agentic-dropzone:production >/dev/null 2>&1; then
    print_error "Production image not found. Please build it first with: docker build -t agentic-dropzone:production ."
    exit 1
fi

# Create output directories
mkdir -p "$(pwd)/container_output"
mkdir -p "$(pwd)/container_logs"

print_status "Starting production container..."

# Run the production container
docker run -d \
    --name agentic-dropzone-prod \
    --restart unless-stopped \
    -v "$HOME/.claude:/home/dropzone/.claude:ro" \
    -v "$(pwd)/container_output:/workspace/test_output" \
    -v "$(pwd)/container_logs:/workspace/logs" \
    -v "$(pwd)/drops-container.yaml:/workspace/drops.yaml:ro" \
    agentic-dropzone:production

if [ $? -eq 0 ]; then
    print_success "Production container started successfully"
    print_status "Container ID: $(docker ps -q -f name=agentic-dropzone-prod)"
    print_status "Logs: docker logs -f agentic-dropzone-prod"
    print_status "Stop: docker stop agentic-dropzone-prod"
    print_status "Remove: docker rm agentic-dropzone-prod"
else
    print_error "Failed to start production container"
    exit 1
fi

print_header "📋 Container Status"
docker ps -f name=agentic-dropzone-prod

print_header "📊 Quick Test"
print_status "Creating test file to verify functionality..."

# Wait a moment for container to start
sleep 3

# Create a test file
docker exec agentic-dropzone-prod bash -c "echo 'Production test - $(date)' > /workspace/agentic_drop_zone/echo_zone/production-test.txt"

print_success "Test file created. Check logs with: docker logs -f agentic-dropzone-prod"
print_status "Output will be in: $(pwd)/container_output/"