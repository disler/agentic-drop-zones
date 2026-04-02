---
name: Analyze GitHub Issue
tools:
  bash: true
  read: true
  write: true
  list: true
description: Analyze GitHub issue and create implementation specification
---

# Analyze GitHub Issue

This command analyzes a GitHub issue marked as "ready for development" and creates a comprehensive implementation specification.

## Variables

ISSUE_NUMBER: [[ISSUE_NUMBER]]
ISSUE_TITLE: [[ISSUE_TITLE]]
ISSUE_BODY: [[ISSUE_BODY]]
ISSUE_URL: [[ISSUE_URL]]
REPO_PATH: [[REPO_PATH]]
SPECS_FOLDER: [[SPECS_FOLDER]]
OUTPUT_FILE: [[OUTPUT_FILE]]

## Workflow

### 1. Start Progress Tracking
- Add "in-progress" label to the issue: `gh issue edit ISSUE_NUMBER --add-label "in-progress"`
- Post initial comment to the issue:
  ```bash
  gh issue comment ISSUE_NUMBER --body "🤖 **Analysis Started**

  The Agentic GitHub Issues system has begun analyzing this issue.

  **Progress:**
  - ✅ Issue detected and queued for analysis
  - 🔄 Analyzing repository structure and codebase
  - ⏳ Extracting requirements and creating implementation plan
  - ⏳ Generating comprehensive specification document

  This comment will be updated with progress and results."
  ```

### 2. Repository Analysis
- Navigate to the repository: `REPO_PATH`
- Analyze the codebase structure to understand the project context
- Identify relevant files, directories, and technologies used
- Review existing documentation and README files

### 3. Issue Analysis
- Parse the issue title: `ISSUE_TITLE`
- Analyze the issue description: `ISSUE_BODY`
- Extract requirements, user stories, and acceptance criteria
- Identify dependencies and potential blockers
- Categorize the issue type (feature, bug fix, enhancement, etc.)

### 4. Technical Assessment
- Assess the technical complexity and scope
- Identify affected components and modules
- Determine required skills and technologies
- Estimate development effort and timeline
- Identify potential risks and mitigation strategies

### 5. Create Implementation Specification
Create a comprehensive markdown file at `SPECS_FOLDER/OUTPUT_FILE` with the following structure:

```markdown
# Issue Analysis: [ISSUE_TITLE]

## 📋 Issue Overview
- **Issue Number**: #[ISSUE_NUMBER]
- **Issue URL**: [ISSUE_URL]
- **Type**: [Feature/Bug/Enhancement/etc.]
- **Priority**: [High/Medium/Low]
- **Complexity**: [Simple/Medium/Complex]
- **Estimated Effort**: [Hours/Days]

## 📝 Requirements Analysis
### Functional Requirements
- [ ] Requirement 1
- [ ] Requirement 2
- [ ] Requirement 3

### Non-Functional Requirements
- [ ] Performance requirements
- [ ] Security considerations
- [ ] Accessibility requirements
- [ ] Browser/platform compatibility

## 🎯 Acceptance Criteria
- [ ] Criteria 1: [Specific, measurable outcome]
- [ ] Criteria 2: [Specific, measurable outcome]
- [ ] Criteria 3: [Specific, measurable outcome]

## 🏗️ Implementation Plan
### Phase 1: [Phase Name]
- [ ] Task 1
- [ ] Task 2
- [ ] Task 3

### Phase 2: [Phase Name]
- [ ] Task 1
- [ ] Task 2

### Phase 3: [Phase Name]
- [ ] Task 1
- [ ] Task 2

## 📁 Affected Files/Components
- `path/to/file1.js` - [Description of changes]
- `path/to/file2.css` - [Description of changes]
- `path/to/component/` - [Description of changes]

## 🔗 Dependencies
- [ ] Dependency 1: [Description]
- [ ] Dependency 2: [Description]
- [ ] External libraries/APIs needed

## ⚠️ Risks & Considerations
- **Risk 1**: [Description and mitigation]
- **Risk 2**: [Description and mitigation]
- **Technical Debt**: [Any technical debt implications]

## 🧪 Testing Strategy
- [ ] Unit tests for [specific components]
- [ ] Integration tests for [specific flows]
- [ ] E2E tests for [user journeys]
- [ ] Manual testing checklist

## 📚 Documentation Updates
- [ ] Update README if needed
- [ ] Update API documentation
- [ ] Update user guides
- [ ] Update changelog

## 🚀 Deployment Considerations
- [ ] Database migrations needed
- [ ] Environment variables
- [ ] Feature flags
- [ ] Rollback plan

## ✅ Definition of Done
- [ ] All acceptance criteria met
- [ ] Code reviewed and approved
- [ ] Tests written and passing
- [ ] Documentation updated
- [ ] Deployed to staging
- [ ] QA testing completed
- [ ] Deployed to production
```

### 6. File Management
- Ensure the `SPECS_FOLDER` directory exists, create if necessary
- Save the analysis file with proper naming: `issue-{number}-{title-slug}.md`
- Display the full path to the created specification file
- Provide a summary of the analysis and next steps

### 7. Complete Progress Tracking
- Post completion comment to the issue:
  ```bash
  gh issue comment ISSUE_NUMBER --body "✅ **Analysis Complete**

  The issue analysis has been completed successfully!

  **Results:**
  - 📋 Comprehensive implementation specification created
  - 📁 Specification file: \`SPECS_FOLDER/OUTPUT_FILE\`
  - 🎯 Acceptance criteria defined and validated
  - 🏗️ Implementation plan with phased approach
  - ⚠️ Risks and dependencies identified
  - 🧪 Testing strategy outlined

  **Next Steps:**
  1. Review the specification document
  2. Assign developers to implementation phases
  3. Begin development following the outlined plan

  The issue has been labeled as 'analysis-complete' and is ready for development assignment."
  ```
- Remove "in-progress" label: `gh issue edit ISSUE_NUMBER --remove-label "in-progress"`
- The system will automatically add "analysis-complete" and remove "ready for development" labels

## Output Format
Display a professional summary panel showing:
- Issue details processed
- Specification file created
- Key findings and recommendations
- Suggested next steps for development team