#!/bin/bash

# GitHub Issues Create Meaningful Script
# Creates a small, meaningful test issue for workflow testing

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "🎯 Creating Meaningful Test Issue"

# Get repository path from config
REPO_PATH=$(python3 << 'EOF'
import yaml
import sys

try:
    with open("drops-gh.yaml", 'r') as f:
        config = yaml.safe_load(f)
    
    if config and 'github_issue_zones' in config and config['github_issue_zones']:
        repo_path = config['github_issue_zones'][0].get('repo_path', '')
        print(repo_path)
    else:
        sys.exit(1)
except:
    sys.exit(1)
EOF
)

if [ $? -ne 0 ] || [ -z "$REPO_PATH" ]; then
    print_error "Could not extract repository path from configuration"
    exit 1
fi

print_section "Repository Analysis"
printf "📂 Repository: ${YELLOW}$REPO_PATH${RESET}\n"

# Change to repository directory to analyze the project
cd "$REPO_PATH" || exit 1

# Quick project analysis
print_status "Analyzing project structure..."

# Check if it's a web application
HAS_FRONTEND=$(find . -name "package.json" -o -name "frontend" -o -name "client" | head -1)
HAS_BACKEND=$(find . -name "requirements.txt" -o -name "Pipfile" -o -name "backend" -o -name "server" | head -1)
HAS_DOCKER=$(find . -name "Dockerfile" -o -name "docker-compose.yml" | head -1)

print_section "Project Analysis Results"
if [ -n "$HAS_FRONTEND" ]; then
    printf "🌐 Frontend detected: ${GREEN}Yes${RESET}\n"
fi
if [ -n "$HAS_BACKEND" ]; then
    printf "⚙️  Backend detected: ${GREEN}Yes${RESET}\n"
fi
if [ -n "$HAS_DOCKER" ]; then
    printf "🐳 Docker detected: ${GREEN}Yes${RESET}\n"
fi

print_section "Creating Small Test Issue"

# Create a small, meaningful issue based on project type
ISSUE_TITLE="Add health check endpoint"
ISSUE_BODY="## Overview
Add a simple health check endpoint to monitor application status.

## Requirements
- Create a \`/health\` endpoint that returns application status
- Return JSON response with status and timestamp
- Include basic system information (uptime, version)
- Ensure endpoint is accessible without authentication

## Acceptance Criteria
- [ ] \`GET /health\` endpoint returns 200 status
- [ ] Response includes \`{\"status\": \"healthy\", \"timestamp\": \"...\", \"uptime\": \"...\"}\`
- [ ] Endpoint responds within 100ms
- [ ] No authentication required
- [ ] Works in all environments (dev, staging, prod)

## Technical Notes
- Keep implementation simple and lightweight
- Use existing framework patterns
- Add appropriate logging
- Consider adding to monitoring/alerting

## Benefits
- Enables monitoring and alerting
- Helps with load balancer health checks
- Provides quick application status verification
- Foundation for more detailed health metrics

This is a small, self-contained feature perfect for testing the complete development workflow."

print_status "Creating issue: $ISSUE_TITLE"

# Create the issue
if ISSUE_URL=$(gh issue create --title "$ISSUE_TITLE" --body "$ISSUE_BODY" --label "ready for development"); then
    ISSUE_NUMBER=$(echo "$ISSUE_URL" | grep -o '[0-9]*$')
    print_success "Test issue created successfully!"
    printf "📋 Issue: ${CYAN}#$ISSUE_NUMBER${RESET}\n"
    printf "🔗 URL: ${GRAY}$ISSUE_URL${RESET}\n"
    printf "📝 Title: ${YELLOW}$ISSUE_TITLE${RESET}\n"
    printf "🏷️  Label: ${GREEN}ready for development${RESET}\n"
    
    print_section "Issue Characteristics"
    printf "✅ ${GREEN}Small scope${RESET} - Single endpoint implementation\n"
    printf "✅ ${GREEN}Self-contained${RESET} - No complex dependencies\n"
    printf "✅ ${GREEN}Testable${RESET} - Clear acceptance criteria\n"
    printf "✅ ${GREEN}Meaningful${RESET} - Real-world utility (health monitoring)\n"
    printf "✅ ${GREEN}Quick to implement${RESET} - Perfect for workflow testing\n"
    
    print_section "Workflow Testing"
    printf "This issue will test the complete workflow:\n"
    printf "1. ${CYAN}Analysis${RESET} - Analyze requirements and create specification\n"
    printf "2. ${CYAN}Tasks${RESET} - Break down into implementation tasks\n"
    printf "3. ${CYAN}Implementation${RESET} - Create the health endpoint\n"
    printf "4. ${CYAN}Testing${RESET} - Create and run tests\n"
    printf "5. ${CYAN}Documentation${RESET} - Document the new endpoint\n"
    
    print_section "Next Steps"
    printf "⏱️  The workflow monitor should detect this issue within ${YELLOW}30 seconds${RESET}\n"
    printf "🔍 Monitor progress with: ${GREEN}make gh-run-all${RESET}\n"
    printf "📊 Check status with: ${GREEN}make gh-issues-debug${RESET}\n"
else
    print_error "Failed to create test issue"
    exit 1
fi