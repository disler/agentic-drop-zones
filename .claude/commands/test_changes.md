---
name: Test Changes
tools:
  bash: true
  read: true
  write: true
  list: true
description: Create and execute comprehensive tests for implemented features
---

# Test Changes

This command creates and executes comprehensive tests for all implemented features, validating that the implementation meets requirements.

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
  gh issue comment ISSUE_NUMBER --body "🧪 **Testing Phase Started**

  Creating comprehensive test suite for all implemented features.

  **Progress:**
  - ✅ Implementation review completed
  - 🔄 Analyzing test requirements
  - ⏳ Creating unit tests
  - ⏳ Creating integration tests
  - ⏳ Executing test suite
  - ⏳ Generating coverage reports

  This will ensure all functionality works as specified."
  ```

### 2. Copy Files from Previous Phases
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
  for file in "[[OUTPUT_FILE]]" "issue-[[ISSUE_NUMBER]]-implementation-summary.md"; do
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
- Clean up empty previous phase directory:
  ```bash
  if [ -z "$(ls -A "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]")" ]; then
      rmdir "[[SPECS_FOLDER]]/[[PREVIOUS_PHASE_FOLDER]]"
      echo "✅ Cleaned up empty previous phase directory"
  fi
  ```

### 3. Analyze Implementation for Testing
- Review the implementation summary to understand what was built
- Examine each completed task to identify testable components
- Analyze the original acceptance criteria from the analysis
- Identify all public APIs, functions, and endpoints that need testing
- Map out integration points that require testing
- Determine edge cases and error conditions to test

### 4. Create Test Strategy
Create a comprehensive test strategy file: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-test-strategy.md`

Include:
- **Test Scope**: What will be tested
- **Test Types**: Unit, integration, end-to-end, performance
- **Test Environment**: Setup requirements
- **Test Data**: Required test datasets
- **Coverage Goals**: Minimum coverage percentages
- **Success Criteria**: What constitutes passing tests

### 5. Create Unit Tests
For each implemented component:

#### 5.1 Identify Testable Units
- Functions and methods
- Classes and modules
- API endpoints
- Database operations
- Utility functions

#### 5.2 Write Unit Tests
Create test files following project conventions:
- Test file naming (e.g., `test_component.py`, `component.test.js`)
- Test structure and organization
- Mocking external dependencies
- Testing both success and failure cases
- Edge case testing

#### 5.3 Test Coverage
Ensure comprehensive coverage:
- All public methods tested
- Error conditions tested
- Boundary conditions tested
- Input validation tested

### 6. Create Integration Tests
Test how components work together:

#### 6.1 API Integration Tests
- Test complete request/response cycles
- Test authentication and authorization
- Test data flow between components
- Test error handling across components

#### 6.2 Database Integration Tests
- Test data persistence
- Test query operations
- Test transaction handling
- Test data integrity constraints

#### 6.3 Service Integration Tests
- Test communication between services
- Test external API integrations
- Test message queue operations
- Test file system operations

### 7. Create End-to-End Tests
Test complete user workflows:
- User registration and login flows
- Complete feature workflows
- Cross-browser compatibility (if web app)
- Mobile responsiveness (if applicable)

### 8. Execute Test Suite
Run all tests and capture results:

```bash
# Run unit tests
npm test # or pytest, or appropriate test runner
UNIT_RESULTS=$?

# Run integration tests
npm run test:integration
INTEGRATION_RESULTS=$?

# Run end-to-end tests
npm run test:e2e
E2E_RESULTS=$?

# Generate coverage report
npm run test:coverage
```

### 9. Analyze Test Results
Create test results file: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-test-results.md`

Include:
- **Test Execution Summary**
  - Total tests run
  - Tests passed/failed
  - Test execution time
  - Coverage percentage

- **Failed Test Analysis**
  - List of failed tests
  - Failure reasons
  - Required fixes

- **Coverage Analysis**
  - Coverage by component
  - Uncovered code areas
  - Coverage improvement recommendations

### 10. Handle Test Failures
If tests fail:
- Document all failures in detail
- Analyze root causes
- Determine if issues are in tests or implementation
- Create fix recommendations
- Post detailed failure report to GitHub issue
- Add "tests-failing" label and stop processing

### 11. Create Test Documentation
Create comprehensive test documentation: `SPECS_FOLDER/CURRENT_PHASE_FOLDER/issue-[[ISSUE_NUMBER]]-test-documentation.md`

Include:
- How to run tests locally
- Test environment setup
- Test data requirements
- Continuous integration setup
- Test maintenance guidelines

### 12. Update GitHub Issue with Test Results
Post comprehensive test results:

```bash
gh issue comment ISSUE_NUMBER --body "🧪 **Testing Results**

Comprehensive test suite execution completed!

## Test Summary
- **Total Tests**: {total_count}
- **Passed**: {passed_count} ✅
- **Failed**: {failed_count} ❌
- **Coverage**: {coverage_percentage}%
- **Execution Time**: {execution_time}

## Test Types Executed
- ✅ Unit Tests: {unit_count} tests
- ✅ Integration Tests: {integration_count} tests  
- ✅ End-to-End Tests: {e2e_count} tests

## Coverage Analysis
- **Components Tested**: {component_list}
- **API Endpoints**: {endpoint_coverage}%
- **Business Logic**: {logic_coverage}%
- **Error Handling**: {error_coverage}%

## Quality Metrics
- All acceptance criteria validated ✅
- Edge cases covered ✅
- Error conditions tested ✅
- Performance benchmarks met ✅

**Status**: {PASS/FAIL}
**Next**: Ready for documentation phase"
```

### 13. Complete Progress Tracking
- Post completion comment:
  ```bash
  gh issue comment ISSUE_NUMBER --body "✅ **Testing Phase Complete**

  Comprehensive testing completed with {coverage}% coverage!

  **Testing Results:**
  - 🧪 {total_tests} tests created and executed
  - 📊 {coverage}% code coverage achieved
  - ✅ All acceptance criteria validated
  - 🔍 Edge cases and error conditions tested
  - 📁 Test files: \`SPECS_FOLDER/CURRENT_PHASE_FOLDER/\`

  **Quality Assurance:**
  - All implemented features thoroughly tested
  - Integration points validated
  - Performance requirements verified
  - Security considerations tested

  **Next Steps:**
  1. All tests are passing and documented
  2. Code quality meets project standards
  3. Ready for final documentation phase

  The implementation is now fully tested and validated."
  ```
- Remove "in-progress" label: `gh issue edit ISSUE_NUMBER --remove-label "in-progress"`
- The system will automatically transition to the next phase label

## Error Handling

If critical tests fail:
- Add "tests-failing" label
- Document all failures comprehensively
- Provide clear remediation steps
- Block progression until tests pass

## Output Format
Display a professional summary showing:
- Test execution results
- Coverage statistics
- Quality metrics achieved
- Test documentation created
- Next phase preparation status