# Configurable GitHub Issues Validation Framework

## Overview

The Configurable GitHub Issues Validation Framework replaces hard-coded validation logic with a flexible, configuration-driven system. This allows workflows to define custom validation rules for task detection, dependency checking, and phase requirements through the `drops-gh.yaml` configuration file.

## Configuration Schema Reference

### Validation Configuration Structure

```yaml
validation:
  task_detection:
    patterns:
      - "Task Checklist"
      - "Implementation Task Breakdown"
      - "Task \\d+:"
      - "- \\[[ x]\\]"
    content_requirements:
      - "numbered_tasks"
      - "github_checklist"
    search_locations:
      - "issue_body"
      - "issue_comments"
  dependency_check:
    method: "content_validation" | "file_validation"
    source: "github_comments" | "issue_body" | "specs_folder"
    required_patterns:
      - "Task Checklist"
    required_files:
      - "task-summary.md"
      - "issue-{issue_number}-task-*.md"
```

### Configuration Fields

#### `task_detection`
- **`patterns`** (array): Regular expressions to search for task indicators
- **`content_requirements`** (array): Content type requirements (e.g., "numbered_tasks", "github_checklist")
- **`search_locations`** (array): Where to search ("issue_body", "issue_comments")

#### `dependency_check`
- **`method`** (string): Validation method ("content_validation" or "file_validation")
- **`source`** (string): Data source for validation
- **`required_patterns`** (array): Required regex patterns for content validation
- **`required_files`** (array): Required file patterns for file validation

## PhaseValidator API Documentation

### Class: `PhaseValidator`

The `PhaseValidator` class provides configurable validation for workflow phases.

#### Constructor

```python
PhaseValidator(validation_config: Optional[ValidationConfig] = None)
```

- **`validation_config`**: Optional validation configuration. If None, uses default patterns for backward compatibility.

#### Methods

##### `validate_phase_requirements(issue, phase, zone) -> bool`

Validates that phase requirements are met based on configuration.

**Parameters:**
- `issue` (GitHubIssue): The GitHub issue to validate
- `phase` (str): Current phase name
- `zone` (GitHubIssueZone): Zone configuration

**Returns:** `bool` - True if requirements are met

##### `validate_dependencies(issue, phase, zone, depends_on) -> bool`

Validates dependencies based on configuration.

**Parameters:**
- `issue` (GitHubIssue): The GitHub issue to validate
- `phase` (str): Current phase name
- `zone` (GitHubIssueZone): Zone configuration
- `depends_on` (str): Previous phase dependency

**Returns:** `bool` - True if dependencies are satisfied

## Migration Guide for Existing Workflows

### Automatic Backward Compatibility

Existing workflows without validation configuration will continue to work unchanged. The system automatically falls back to the original hard-coded patterns when no validation config is present.

### Adding Validation Configuration

To add configurable validation to an existing workflow:

1. **Add validation section to phase configuration:**

```yaml
- phase: "implement"
  folder: "03-implement"
  # ... existing configuration ...
  validation:
    task_detection:
      patterns:
        - "Task Checklist"
        - "Implementation Task Breakdown"
      search_locations:
        - "issue_body"
        - "issue_comments"
    dependency_check:
      method: "file_validation"
      required_files:
        - "task-summary.md"
```

2. **Test the configuration** by running the workflow with existing issues
3. **Gradually customize** patterns and requirements as needed

### Migration Checklist

- [ ] Backup existing `drops-gh.yaml` configuration
- [ ] Add validation configuration to phases that need custom validation
- [ ] Test with existing issues to ensure compatibility
- [ ] Update agent prompts if using custom task formats
- [ ] Monitor logs for validation errors during transition

## Validation Configuration Examples

### Example 1: Custom Task Detection Patterns

```yaml
validation:
  task_detection:
    patterns:
      - "TODO List"
      - "Action Items"
      - "Step \\d+:"
      - "\\* \\[[ x]\\]"  # Bullet checkboxes
    search_locations:
      - "issue_body"
      - "issue_comments"
```

### Example 2: File-Based Dependency Validation

```yaml
validation:
  dependency_check:
    method: "file_validation"
    required_files:
      - "analysis-{issue_number}.md"
      - "requirements-*.md"
      - "task-breakdown.json"
```

### Example 3: Content-Based Dependency Validation

```yaml
validation:
  dependency_check:
    method: "content_validation"
    source: "github_comments"
    required_patterns:
      - "Analysis Complete"
      - "Requirements Validated"
      - "Ready for Implementation"
```

### Example 4: Multi-Phase Validation

```yaml
workflow:
  - phase: "tasks"
    validation:
      task_detection:
        patterns:
          - "Task Breakdown"
          - "Implementation Plan"
        content_requirements:
          - "numbered_tasks"
      dependency_check:
        method: "content_validation"
        source: "github_comments"
        required_patterns:
          - "Analysis Complete"
  
  - phase: "implement"
    validation:
      task_detection:
        patterns:
          - "Task \\d+:"
          - "- \\[x\\]"  # Completed tasks
      dependency_check:
        method: "file_validation"
        required_files:
          - "task-summary.md"
          - "issue-{issue_number}-task-*.md"
```

## Troubleshooting Guide

### Common Issues

#### 1. Validation Always Fails

**Symptoms:** Phase validation consistently returns false

**Causes:**
- Incorrect regex patterns in configuration
- Wrong search locations specified
- Missing required content in issues/comments

**Solutions:**
- Test regex patterns with online regex testers
- Verify search locations contain expected content
- Add debug logging to see what content is being searched

#### 2. Backward Compatibility Broken

**Symptoms:** Existing workflows stop working after adding validation config

**Causes:**
- Overly restrictive validation patterns
- Missing fallback configuration

**Solutions:**
- Start with permissive patterns and gradually restrict
- Ensure default patterns are included in custom configuration
- Test with existing issues before deploying

#### 3. File Dependencies Not Found

**Symptoms:** File validation fails even when files exist

**Causes:**
- Incorrect file path patterns
- Missing placeholder replacement
- Wrong specs folder configuration

**Solutions:**
- Verify file paths in specs folder
- Check placeholder syntax: `{issue_number}`, not `{{issue_number}}`
- Ensure specs_folder path is correct in zone configuration

#### 4. Performance Issues

**Symptoms:** Slow validation processing

**Causes:**
- Complex regex patterns
- Large comment histories
- Inefficient search locations

**Solutions:**
- Simplify regex patterns
- Limit search to recent comments
- Use file validation instead of content validation when possible

### Debug Configuration

To debug validation issues, add logging to see what content is being validated:

```python
# Temporary debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# In PhaseValidator methods, add:
logger.debug(f"Searching for patterns: {patterns}")
logger.debug(f"Search text length: {len(search_text)}")
logger.debug(f"Found matches: {[p for p in patterns if re.search(p, search_text)]}")
```

### Validation Testing

Test validation configuration with a simple script:

```python
import re

# Test patterns
patterns = ["Task \\d+:", "- \\[[ x]\\]"]
test_content = """
Task 1: Implement feature
- [x] Complete analysis
- [ ] Write code
"""

for pattern in patterns:
    if re.search(pattern, test_content, re.IGNORECASE):
        print(f"✅ Pattern '{pattern}' matches")
    else:
        print(f"❌ Pattern '{pattern}' does not match")
```

## Best Practices

### Configuration Design

1. **Start Simple**: Begin with basic patterns and add complexity gradually
2. **Test Thoroughly**: Validate configuration with existing issues before deployment
3. **Document Patterns**: Comment complex regex patterns for future maintenance
4. **Use Fallbacks**: Always provide backward compatibility for existing workflows

### Pattern Writing

1. **Escape Special Characters**: Use `\\` for literal backslashes in YAML
2. **Case Insensitive**: Patterns are matched case-insensitively by default
3. **Anchor Appropriately**: Use `^` and `$` anchors when needed for exact matches
4. **Test Regex**: Validate patterns with online tools before deployment

### Performance Optimization

1. **Limit Search Scope**: Only search necessary locations (issue_body vs issue_comments)
2. **Use File Validation**: Prefer file-based validation over content parsing when possible
3. **Optimize Patterns**: Use specific patterns rather than broad wildcards
4. **Cache Results**: Consider caching validation results for repeated checks

## Future Extensions

The validation framework is designed for extensibility:

- **Custom Validation Methods**: Add new validation methods beyond content/file validation
- **Plugin System**: Support for custom validation plugins
- **Conditional Validation**: Validation rules based on issue labels or metadata
- **Multi-Source Validation**: Combine multiple validation sources and methods
- **Validation Metrics**: Track validation performance and success rates