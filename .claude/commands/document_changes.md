---
name: Document Changes
tools:
  bash: true
  read: true
  write: true
  list: true
description: Create comprehensive documentation for all implemented changes
---

# Document Changes

This command creates comprehensive documentation for all implemented changes, providing complete project documentation updates.

## Variables

ISSUE_NUMBER: [[ISSUE_NUMBER]]
ISSUE_TITLE: [[ISSUE_TITLE]]
ISSUE_BODY: [[ISSUE_BODY]]
ISSUE_URL: [[ISSUE_URL]]
REPO_PATH: [[REPO_PATH]]
SPECS_FOLDER: [[SPECS_FOLDER]]
OUTPUT_FILE: [[OUTPUT_FILE]]
CURRENT_PHASE_FOLDER: [[CURRENT_PHASE_FOLDER]]
PREVIOUS_PHASE_FOLDER: [[PREVIOUS_PHASE_FOLDER]]

## Workflow

### 1. Start Progress Tracking
- Add "in-progress" label to the issue: `gh issue edit ISSUE_NUMBER --add-label "in-progress"`
- Post initial comment to the issue:
  ```bash
  gh issue comment ISSUE_NUMBER --body "📚 **Documentation Phase Started**

  Creating comprehensive documentation for all implemented changes.

  **Progress:**
  - ✅ Gathering all implementation artifacts
  - 🔄 Analyzing changes and impact
  - ⏳ Creating user documentation
  - ⏳ Updating technical documentation
  - ⏳ Creating deployment guides
  - ⏳ Updating API documentation

  This will provide complete documentation for the new features."
  ```

### 2. Gather All Phase Artifacts
- Navigate to the repository: `REPO_PATH`
- Validate phase folder structure:
  ```bash
  PHASE_DIR="[[CURRENT_PHASE_FOLDER]]"
  if [[ "$PHASE_DIR" == *"/"* ]]; then
      echo "❌ ERROR: Phase folder cannot contain slashes"
      exit 1
  fi
  mkdir -p "[[SPECS_FOLDER]]/$PHASE_DIR"
  ```
- Verify required files exist before moving:
  ```bash
  for file in "[[OUTPUT_FILE]]" "issue-[[ISSUE_NUMBER]]-implementation-summary.md" "issue-[[ISSUE_NUMBER]]-test-results.md" "issue-[[ISSUE_NUMBER]]-test-documentation.md"; do
      if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/$file" ]; then
          echo "❌ ERROR: Required file $file not found"
          exit 1
      fi
  done
  ```
- Move analysis file with robust error handling:
  ```bash
  if mv "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[OUTPUT_FILE]]" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
      echo "✅ Successfully moved analysis file"
      # Verify source no longer exists
      if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/[[OUTPUT_FILE]]" ]; then
          echo "✅ Source file properly removed"
      else
          echo "❌ ERROR: Source file still exists after move"
          exit 1
      fi
  else
      echo "❌ ERROR: Failed to move analysis file"
      exit 1
  fi
  ```
- Move all task files with error handling:
  ```bash
  for task_file in [[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-task-*.md; do
      if [ -f "$task_file" ]; then
          if mv "$task_file" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
              echo "✅ Successfully moved $(basename "$task_file")"
          else
              echo "❌ ERROR: Failed to move $(basename "$task_file")"
              exit 1
          fi
      fi
  done
  ```
- Move implementation summary with error handling:
  ```bash
  if mv "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-implementation-summary.md" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
      echo "✅ Successfully moved implementation summary"
      # Verify source no longer exists
      if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-implementation-summary.md" ]; then
          echo "✅ Source file properly removed"
      else
          echo "❌ ERROR: Source file still exists after move"
          exit 1
      fi
  else
      echo "❌ ERROR: Failed to move implementation summary"
      exit 1
  fi
  ```
- Move test results with error handling:
  ```bash
  if mv "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-test-results.md" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
      echo "✅ Successfully moved test results"
      # Verify source no longer exists
      if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-test-results.md" ]; then
          echo "✅ Source file properly removed"
      else
          echo "❌ ERROR: Source file still exists after move"
          exit 1
      fi
  else
      echo "❌ ERROR: Failed to move test results"
      exit 1
  fi
  ```
- Move test documentation with error handling:
  ```bash
  if mv "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-test-documentation.md" "[[SPECS_FOLDER]]/[[CURRENT_PHASE_FOLDER]]/"; then
      echo "✅ Successfully moved test documentation"
      # Verify source no longer exists
      if [ ! -f "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]/issue-[[ISSUE_NUMBER]]-test-documentation.md" ]; then
          echo "✅ Source file properly removed"
      else
          echo "❌ ERROR: Source file still exists after move"
          exit 1
      fi
  else
      echo "❌ ERROR: Failed to move test documentation"
      exit 1
  fi
  ```
- Clean up empty previous phase directory:
  ```bash
  if [ -z "$(ls -A "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]")" ]; then
      rmdir "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]"
      echo "✅ Cleaned up empty previous phase directory"
  fi
  ```

### 3. Analyze Implementation Impact
Review all artifacts to understand:
- What features were implemented
- What APIs were created or modified
- What configuration changes were made
- What database changes were made
- What dependencies were added
- What security considerations apply
- What performance implications exist

### 4. Create User Documentation
Create user-facing documentation: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-user-documentation.md`

Include:
- **Feature Overview**: What the new feature does
- **Getting Started**: How to access and use the feature
- **Step-by-Step Guides**: Detailed usage instructions
- **Screenshots/Examples**: Visual guides where applicable
- **Common Use Cases**: Typical scenarios and workflows
- **Troubleshooting**: Common issues and solutions
- **FAQ**: Frequently asked questions

### 5. Update Technical Documentation
Create/update technical documentation: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-technical-documentation.md`

Include:
- **Architecture Overview**: How the feature fits into the system
- **Component Descriptions**: What each component does
- **Data Flow**: How data moves through the system
- **Integration Points**: How it connects with existing features
- **Configuration**: Required settings and options
- **Security Considerations**: Authentication, authorization, data protection
- **Performance Considerations**: Scalability, optimization, monitoring

### 6. Create API Documentation
If APIs were created or modified, create: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-api-documentation.md`

Include:
- **Endpoint Descriptions**: Purpose and functionality
- **Request/Response Examples**: Sample calls and responses
- **Authentication Requirements**: How to authenticate
- **Error Codes**: Possible errors and meanings
- **Rate Limiting**: Usage limits and policies
- **SDKs/Libraries**: Available client libraries
- **Changelog**: What changed in this release

### 7. Create Deployment Documentation
Create deployment guide: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-deployment-guide.md`

Include:
- **Prerequisites**: System requirements and dependencies
- **Installation Steps**: Step-by-step deployment process
- **Configuration**: Required environment variables and settings
- **Database Migrations**: Required database changes
- **Verification Steps**: How to verify successful deployment
- **Rollback Procedures**: How to undo the deployment if needed
- **Monitoring**: What to monitor after deployment

### 8. Update Project README
Update the main project README with:
- New feature descriptions
- Updated installation instructions
- New configuration options
- Updated usage examples
- New dependencies
- Updated contribution guidelines

### 9. Create Release Notes
Create comprehensive release notes: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-release-notes.md`

Include:
- **New Features**: What was added
- **Improvements**: What was enhanced
- **Bug Fixes**: What was fixed
- **Breaking Changes**: What might break existing functionality
- **Migration Guide**: How to upgrade from previous versions
- **Known Issues**: Current limitations or bugs
- **Contributors**: Who worked on this release

### 10. Update Code Documentation
Ensure all code has proper documentation:
- Function and method documentation
- Class and module documentation
- Inline comments for complex logic
- Code examples in documentation
- Type annotations where applicable

### 11. Create Maintenance Documentation
Create maintenance guide: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-maintenance-guide.md`

Include:
- **Monitoring**: What metrics to watch
- **Logging**: Where to find logs and what they mean
- **Backup Procedures**: How to backup related data
- **Performance Tuning**: How to optimize performance
- **Troubleshooting**: Common issues and solutions
- **Update Procedures**: How to update the feature

### 12. Validate Documentation Quality
Review all documentation for:
- **Accuracy**: Information is correct and up-to-date
- **Completeness**: All aspects are covered
- **Clarity**: Easy to understand and follow
- **Consistency**: Consistent style and terminology
- **Accessibility**: Readable by target audience
- **Searchability**: Well-organized and indexed

### 13. Create Documentation Branch and Commit Changes
Create a documentation branch and commit all documentation updates:

```bash
# Create and checkout documentation branch
DOC_BRANCH_NAME="docs/issue-ISSUE_NUMBER-$(echo 'ISSUE_TITLE' | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/--*/-/g' | sed 's/^-\|-$//g')"
git checkout -b "$DOC_BRANCH_NAME"

# Add all documentation files
git add README.md
git add docs/
git add SPECS_FOLDER/CURRENT_PHASE_FOLDER/

# Create comprehensive commit message
git commit -m "docs: Add comprehensive documentation for issue #ISSUE_NUMBER

- Add user documentation with step-by-step guides
- Update technical documentation with architecture details
- Create API documentation with examples
- Add deployment guide with prerequisites
- Update README with new features and configuration
- Create maintenance guide for ongoing support

Closes #ISSUE_NUMBER"

# Push the documentation branch
git push -u origin "$DOC_BRANCH_NAME"
```

### 14. Create Documentation Pull Request
Create a pull request for the documentation changes:

```bash
# Create pull request with comprehensive description
gh pr create \
  --title "📚 Documentation: ISSUE_TITLE (#ISSUE_NUMBER)" \
  --body "## 📚 Documentation Updates

This PR adds comprehensive documentation for the feature implemented in issue #ISSUE_NUMBER.

### 📋 Documentation Added
- **User Documentation**: Complete usage guides and tutorials
- **Technical Documentation**: Architecture and implementation details  
- **API Documentation**: Complete API reference with examples
- **Deployment Guide**: Step-by-step deployment instructions
- **Release Notes**: Comprehensive change summary
- **Maintenance Guide**: Ongoing maintenance procedures

### 📁 Files Updated
- \`README.md\` - Updated with new features and configuration
- \`docs/\` - New documentation files added
- \`SPECS_FOLDER/CURRENT_PHASE_FOLDER/\` - Complete specification files

### 🔗 Related Issue
Closes #ISSUE_NUMBER

### ✅ Documentation Quality Checklist
- [x] All features documented
- [x] User guides created  
- [x] Technical details covered
- [x] Deployment procedures documented
- [x] Maintenance guides provided
- [x] Code examples included
- [x] Screenshots/diagrams added where helpful

### 🎯 Review Focus
- Accuracy of technical information
- Clarity of user instructions
- Completeness of coverage
- Consistency with existing documentation

This documentation completes the full development workflow for issue #ISSUE_NUMBER." \
  --assignee "@me"

# Get the PR URL for reference
PR_URL=$(gh pr view --json url -q .url)
```

### 15. Update GitHub Issue with Documentation Summary
Post comprehensive documentation summary:

```bash
gh issue comment ISSUE_NUMBER --body "📚 **Documentation Complete**

Comprehensive documentation created for all implemented changes!

## Documentation Created
- 📖 **User Documentation**: Complete usage guides and tutorials
- 🔧 **Technical Documentation**: Architecture and implementation details
- 🌐 **API Documentation**: Complete API reference and examples
- 🚀 **Deployment Guide**: Step-by-step deployment instructions
- 📋 **Release Notes**: Comprehensive change summary
- 🛠️ **Maintenance Guide**: Ongoing maintenance procedures

## Documentation Locations
- **Main Documentation**: \`SPECS_FOLDER/CURRENT_PHASE_FOLDER/\`
- **Updated README**: Project root README.md
- **Code Documentation**: Inline code comments and docstrings

## Quality Assurance
- ✅ All features documented
- ✅ User guides created
- ✅ Technical details covered
- ✅ Deployment procedures documented
- ✅ Maintenance guides provided

**Status**: All documentation complete and ready for use!"
```

### 14. Complete Progress Tracking
- Post final completion comment:
  ```bash
  gh issue comment ISSUE_NUMBER --body "🎉 **Workflow Complete!**

  The complete development workflow has been successfully executed!

  **Workflow Summary:**
  - ✅ **Analysis**: Comprehensive requirements analysis completed
  - ✅ **Tasks**: Work broken down into {N} manageable tasks
  - ✅ **Implementation**: All {N} tasks implemented successfully
  - ✅ **Testing**: {coverage}% test coverage with all tests passing
  - ✅ **Documentation**: Complete documentation suite created

  **Final Deliverables:**
  - 🔧 Fully implemented feature per specifications
  - 🧪 Comprehensive test suite with {coverage}% coverage
  - 📚 Complete documentation for users and developers
  - 🚀 Ready-to-deploy solution with deployment guides

  **Project Impact:**
  - {List key features delivered}
  - {List technical improvements}
  - {List user benefits}

  This issue is now complete and ready for production deployment!"
  ```
- Remove "in-progress" label: `gh issue edit ISSUE_NUMBER --remove-label "in-progress"`
- The system will automatically add the final "workflow-complete" label

### 15. Create Final Summary
Create a comprehensive workflow summary: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-workflow-summary.md`

Include:
- Complete timeline of the workflow
- Summary of each phase
- Key decisions made
- Lessons learned
- Metrics and statistics
- Final deliverables
- Recommendations for future work

## Output Format
Display a professional summary showing:
- Documentation files created
- README updates completed
- Release notes generated
- Workflow completion status
- Final deliverables summary