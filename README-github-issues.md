# Agentic GitHub Issues Monitor

## Overview
This system monitors GitHub issues in local repositories and automatically processes issues marked as "ready for development" using AI agents to create comprehensive implementation specifications.

## Files Created
- `sfs_agentic_gh_issues.py` - Main GitHub issues monitoring script
- `drops-gh.yaml` - Configuration for GitHub issue zones
- `.claude/commands/analyze_issue.md` - Claude prompt for issue analysis

## Configuration

### drops-gh.yaml
```yaml
github_issue_zones:
  - name: "Issue Analysis Zone"
    description: "Analyzes GitHub issues ready for development and creates implementation specs"
    repo_path: "/home/nic/Development/passive-income/claudify"
    issue_filter:
      labels: ["ready for development"]
      state: "open"
    polling_interval: 30  # seconds
    agent:
      type: "claude_code"
      prompt: ".claude/commands/analyze_issue.md"
      model: "sonnet"
      mcp: ".mcp.json"
    output:
      specs_folder: "specs"
      file_pattern: "issue-{issue_number}-{issue_title_slug}.md"
    processing:
      mark_as_processed: true
      add_label: "analysis-complete"
      remove_label: "ready for development"
```

## Usage

### 1. Create a GitHub Issue Monitor
```bash
make gh-issues
```
This will interactively prompt you for:
- Monitor name (e.g., "claudify-issues")
- Description
- Repository path (absolute path to git repo)
- Issue labels to monitor (default: "ready for development")
- Polling interval (default: 30 seconds)
- Agent model (default: "sonnet")
- Output folder (default: "specs")
- Processing labels

### 2. List All Monitors
```bash
make gh-issues-list
```

### 3. Run Specific Monitor
```bash
make gh-run <monitor-name>
```

### 4. Run All Monitors
```bash
make gh-run-all
```

### 5. Delete a Monitor
```bash
make gh-issues-delete
```

### 6. Create Test Issues
In your repository, create issues with the "ready for development" label:
```bash
cd /home/nic/Development/passive-income/claudify
gh issue create --title "Add user authentication system" --body "Implement JWT-based authentication with login/logout functionality" --label "ready for development"
```

## Output Files
Processed issues create files like:
- `specs/issue-123-add-user-authentication-system.md`

Each spec file contains:
- 📋 Issue Overview (number, URL, type, priority, complexity)
- 📝 Requirements Analysis (functional & non-functional)
- 🎯 Acceptance Criteria (specific, measurable outcomes)
- 🏗️ Implementation Plan (phased approach with tasks)
- 📁 Affected Files/Components
- 🔗 Dependencies
- ⚠️ Risks & Considerations
- 🧪 Testing Strategy
- 📚 Documentation Updates
- 🚀 Deployment Considerations
- ✅ Definition of Done

## Prerequisites
- GitHub CLI (`gh`) installed and authenticated
- Local git repository with GitHub remote
- Issues labeled with "ready for development"
- Environment variables:
  - `ANTHROPIC_API_KEY`
  - `CLAUDE_CODE_PATH`

## Features
- ✅ Real-time GitHub issue monitoring
- ✅ Automatic issue filtering by labels and state
- ✅ AI-powered issue analysis and specification generation
- ✅ Automatic issue label management
- ✅ Professional markdown output with comprehensive checklists
- ✅ Configurable polling intervals
- ✅ Multiple repository support
- ✅ Rich console output with progress tracking

## Separate from File Drop Zones
This system runs independently from the file-based drop zones (`sfs_agentic_drop_zone.py`) and uses its own configuration file (`drops-gh.yaml`).