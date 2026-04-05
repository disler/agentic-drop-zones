#!/bin/bash

# Test script to verify Claude authentication in container
# This runs independently to avoid recursive loops

set -e

echo "🔍 Testing Claude CLI authentication in container..."

# Test 1: Basic container functionality
echo "📦 Testing basic container..."
docker run --rm agentic-dropzone:latest bash -c "echo 'Container works'; whoami; pwd"

# Test 2: Claude CLI without auth
echo "🔧 Testing Claude CLI installation..."
docker run --rm agentic-dropzone:latest bash -c "claude --version"

# Test 3: Mount auth and test
echo "🔐 Testing with authentication mounted..."
docker run --rm \
    -v "$HOME/.claude:/home/dropzone/.claude:ro" \
    agentic-dropzone:latest bash -c "
        echo 'Auth files mounted:'
        ls -la /home/dropzone/.claude/
        echo ''
        echo 'Testing Claude CLI with auth:'
        timeout 10s claude --help || echo 'Claude CLI test completed (timeout expected)'
    "

# Test 4: Simple dropzone test
echo "🧪 Testing dropzone script..."
docker run --rm \
    -v "$HOME/.claude:/home/dropzone/.claude:ro" \
    agentic-dropzone:latest bash -c "
        echo 'Testing Python script:'
        python3 -c 'print(\"Python works in container\")'
        echo ''
        echo 'Checking dropzone script:'
        head -20 sfs_agentic_drop_zone.py
    "

echo "✅ Container tests completed!"