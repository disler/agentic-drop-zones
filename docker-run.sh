#!/bin/bash

# Agentic Drop Zone - Docker Container Runner
# This script builds and runs the containerized dropzone with proper authentication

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

print_header "🐳 Agentic Drop Zone - Docker Container Setup"

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Build the container
print_status "Building Docker container..."
docker build -t agentic-dropzone:latest .

if [ $? -eq 0 ]; then
    print_success "Container built successfully"
else
    print_error "Container build failed"
    exit 1
fi

# Create test directories in container workspace
print_status "Setting up test environment..."

# Create a test file to trigger the dropzone
TEST_DIR="/tmp/dropzone-test"
mkdir -p "$TEST_DIR"

# Create a simple test file
cat > "$TEST_DIR/test-trigger.txt" << 'EOF'
# Test Project Setup

This is a test file to trigger the dropzone and verify authentication works properly.

## Requirements
- Create a simple project structure
- Test authentication with Claude subscription
- Verify container functionality

## Expected Outcome
- No "Credit balance is too low" errors
- Successful Claude Code CLI execution
- Proper subscription authentication
EOF

print_success "Test file created: $TEST_DIR/test-trigger.txt"

# Run the container with proper authentication mounting
print_status "Starting container with authentication..."
print_status "Mounting ~/.claude directory for authentication..."

# Run container with authentication and test directory mounted
docker run -it --rm \
    --name agentic-dropzone-test \
    -v "$HOME/.claude:/home/dropzone/.claude:ro" \
    -v "$TEST_DIR:/workspace/test_input" \
    -v "$(pwd)/test_output:/workspace/test_output" \
    -e ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-}" \
    agentic-dropzone:latest bash -c "
        echo '🔍 Checking authentication setup...'
        ls -la /home/dropzone/.claude/
        echo ''
        echo '🧪 Testing Claude CLI authentication...'
        claude --help
        echo ''
        echo '📋 Container environment:'
        echo 'User: \$(whoami)'
        echo 'Home: \$HOME'
        echo 'Claude config: \$CLAUDE_CONFIG_DIR'
        echo ''
        echo '🚀 Starting dropzone...'
        echo 'Copy test file to trigger processing:'
        echo 'cp /workspace/test_input/test-trigger.txt /workspace/agentic_drop_zone/echo_zone/'
        echo ''
        echo 'Press Ctrl+C to exit when done testing'
        bash
    "

print_success "Container test completed"
print_status "Check the test_output directory for results"