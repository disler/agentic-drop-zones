#!/bin/bash

# GitHub Issues Debug Script
# Investigates issues in the configured repository

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "🔍 GitHub Issues Debug Report"

# Check if config file exists
if [ ! -f "$CONFIG_FILE" ]; then
    print_error "No configuration file found: $CONFIG_FILE"
    exit 1
fi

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

print_section "Repository Information"
printf "📂 Repository Path: ${YELLOW}$REPO_PATH${RESET}\n"

# Check if repository exists
if [ ! -d "$REPO_PATH" ]; then
    print_error "Repository directory does not exist: $REPO_PATH"
    exit 1
fi

if [ ! -d "$REPO_PATH/.git" ]; then
    print_error "Not a git repository: $REPO_PATH"
    exit 1
fi

print_success "Repository exists and is a git repository"

# Change to repository directory
cd "$REPO_PATH" || exit 1

print_section "GitHub CLI Authentication"
if ! command -v gh &> /dev/null; then
    print_error "GitHub CLI (gh) is not installed"
    exit 1
fi

# Check if authenticated
if ! gh auth status &> /dev/null; then
    print_error "GitHub CLI is not authenticated"
    echo "  Run: ${GREEN}gh auth login${RESET} to authenticate"
    exit 1
fi

print_success "GitHub CLI is authenticated"

print_section "Repository Status"
# Get repository info
REPO_INFO=$(gh repo view --json name,owner,url 2>/dev/null)
if [ $? -eq 0 ]; then
    REPO_NAME=$(echo "$REPO_INFO" | jq -r '.name')
    REPO_OWNER=$(echo "$REPO_INFO" | jq -r '.owner.login')
    REPO_URL=$(echo "$REPO_INFO" | jq -r '.url')
    
    printf "📋 Repository: ${CYAN}$REPO_OWNER/$REPO_NAME${RESET}\n"
    printf "🔗 URL: ${GRAY}$REPO_URL${RESET}\n"
else
    print_error "Could not fetch repository information"
    echo "  Make sure you're in a GitHub repository with remote configured"
fi

print_section "All Issues Analysis"

# Get all issues
ALL_ISSUES=$(gh issue list --json number,title,labels,state,assignees --limit 100 2>/dev/null)
if [ $? -ne 0 ]; then
    print_error "Could not fetch issues from repository"
    exit 1
fi

TOTAL_ISSUES=$(echo "$ALL_ISSUES" | jq length)
printf "📊 Total Issues: ${YELLOW}$TOTAL_ISSUES${RESET}\n"

if [ "$TOTAL_ISSUES" -eq 0 ]; then
    print_error "No issues found in repository"
    echo "  Create a test issue with: ${GREEN}gh issue create --title \"Test Issue\" --body \"Test description\" --label \"ready for development\"${RESET}"
    exit 0
fi

print_section "Issues by State"
OPEN_COUNT=$(echo "$ALL_ISSUES" | jq '[.[] | select(.state == "open")] | length')
CLOSED_COUNT=$(echo "$ALL_ISSUES" | jq '[.[] | select(.state == "closed")] | length')

printf "🟢 Open Issues: ${GREEN}$OPEN_COUNT${RESET}\n"
printf "🔴 Closed Issues: ${RED}$CLOSED_COUNT${RESET}\n"

print_section "Available Labels"
# Extract all unique labels
LABELS=$(echo "$ALL_ISSUES" | jq -r '[.[].labels[].name] | unique | .[]' | sort)
LABEL_COUNT=$(echo "$LABELS" | wc -l)

if [ -n "$LABELS" ] && [ "$LABEL_COUNT" -gt 0 ]; then
    printf "🏷️  Found ${YELLOW}$LABEL_COUNT${RESET} unique labels:\n"
    echo "$LABELS" | while read -r label; do
        if [ -n "$label" ]; then
            printf "   • ${CYAN}$label${RESET}\n"
        fi
    done
else
    print_error "No labels found on any issues"
fi

print_section "Target Label Analysis"
TARGET_LABEL="ready for development"
printf "🎯 Looking for label: ${YELLOW}\"$TARGET_LABEL\"${RESET}\n"

# Check for exact match
EXACT_MATCH=$(echo "$ALL_ISSUES" | jq --arg label "$TARGET_LABEL" '[.[] | select(.labels[].name == $label)] | length')
printf "📍 Exact matches: ${GREEN}$EXACT_MATCH${RESET}\n"

# Check for similar labels (case insensitive, partial matches)
SIMILAR_LABELS=$(echo "$LABELS" | grep -i "ready\|development\|dev" || true)
if [ -n "$SIMILAR_LABELS" ]; then
    printf "🔍 Similar labels found:\n"
    echo "$SIMILAR_LABELS" | while read -r label; do
        if [ -n "$label" ]; then
            COUNT=$(echo "$ALL_ISSUES" | jq --arg label "$label" '[.[] | select(.labels[].name == $label)] | length')
            printf "   • ${CYAN}$label${RESET} (${YELLOW}$COUNT${RESET} issues)\n"
        fi
    done
else
    printf "❌ No similar labels found\n"
fi

print_section "Open Issues with Labels"
if [ "$OPEN_COUNT" -gt 0 ]; then
    printf "📋 Open issues and their labels:\n"
    echo "$ALL_ISSUES" | jq -r '.[] | select(.state == "open") | "\(.number): \(.title) | Labels: \([.labels[].name] | join(", "))"' | while read -r line; do
        if [ -n "$line" ]; then
            printf "   ${GRAY}#${line}${RESET}\n"
        fi
    done
else
    printf "❌ No open issues found\n"
fi

print_section "Recommendations"
if [ "$EXACT_MATCH" -eq 0 ]; then
    printf "💡 ${YELLOW}No issues found with \"ready for development\" label${RESET}\n"
    printf "\n${BOLD}Options:${RESET}\n"
    printf "1. Create a test issue:\n"
    printf "   ${GREEN}gh issue create --title \"Test Feature\" --body \"Test description\" --label \"ready for development\"${RESET}\n"
    printf "\n2. Add label to existing issue:\n"
    printf "   ${GREEN}gh issue edit <issue_number> --add-label \"ready for development\"${RESET}\n"
    printf "\n3. Update configuration to use existing labels:\n"
    if [ -n "$SIMILAR_LABELS" ]; then
        echo "$SIMILAR_LABELS" | head -3 | while read -r label; do
            if [ -n "$label" ]; then
                printf "   ${GREEN}Use label: \"$label\"${RESET}\n"
            fi
        done
    fi
else
    printf "✅ ${GREEN}Found $EXACT_MATCH issue(s) with target label${RESET}\n"
    printf "   The monitoring system should detect these issues\n"
fi

printf "\n"