# Agentic Drop Zone - Test Documentation

## Overview
This document provides comprehensive guidance for running, maintaining, and extending the test suite for the Agentic Drop Zone system.

## Test Suite Structure

### Directory Organization
```
tests/
├── __init__.py                 # Test package initialization
├── conftest.py                 # Shared fixtures and configuration
├── test_config.py              # Configuration model tests
├── test_agents.py              # Agent processing tests (partial)
├── test_event_handler.py       # Event handling tests (partial)
├── test_main_app.py           # Main application tests
├── test_environment.py        # Environment variable tests
├── test_integration.py        # Integration workflow tests (partial)
├── fixtures/                  # Test data and sample files
│   ├── configs/              # Sample configuration files
│   ├── prompts/              # Test prompt templates
│   └── test_files/           # Sample files for processing
└── utils/                    # Test utilities and helpers
    ├── __init__.py
    ├── mock_helpers.py       # Reusable mock objects
    └── test_helpers.py       # Test utility functions
```

### Configuration Files
```
pytest.ini                    # Pytest configuration
requirements-test.txt         # Test dependencies
.coveragerc                  # Coverage configuration (optional)
htmlcov/                     # Coverage HTML reports
```

## Running Tests

### Basic Test Execution
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_config.py

# Run specific test class
pytest tests/test_config.py::TestDropZone

# Run specific test method
pytest tests/test_config.py::TestDropZone::test_drop_zone_minimal_config
```

### Coverage Reporting
```bash
# Run with coverage report
pytest --cov=sfs_agentic_drop_zone --cov-report=html --cov-report=term-missing

# View coverage in browser
open htmlcov/index.html
```

### Test Categories
```bash
# Run only unit tests (when implemented)
pytest -m unit

# Run only integration tests (when implemented)  
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

## Test Configuration

### pytest.ini Settings
```ini
[tool:pytest]
testpaths = tests
asyncio_mode = auto
addopts = --cov=sfs_agentic_drop_zone --cov-report=html --cov-report=term-missing -v
python_files = test_*.py *_test.py
python_classes = Test*
python_functions = test_*
markers =
    unit: Unit tests
    integration: Integration tests
    slow: Slow running tests
```

### Dependencies
```bash
# Install test dependencies
pip install -r requirements-test.txt

# Core testing packages
pytest>=7.0
pytest-asyncio>=0.21
pytest-mock>=3.10
pytest-cov>=4.0
coverage>=7.0

# Production dependencies for testing
pydantic
watchdog
pyyaml
python-dotenv
rich
claude-code-sdk
```

## Test Fixtures Reference

### Shared Fixtures (conftest.py)

#### Directory and File Fixtures
- `temp_dir`: Temporary directory for test files
- `config_file`: Sample YAML configuration file
- `prompt_file_simple`: Basic prompt template
- `prompt_file_complex`: Advanced prompt template
- `test_file_txt`: Sample text file
- `test_file_md`: Sample markdown file
- `zone_input_dir`: Directory with test files
- `multiple_zone_dirs`: Multiple directories for wildcard testing

#### Configuration Fixtures  
- `sample_config_data`: Basic drop zone configuration
- `complex_config_data`: Multi-zone configuration
- `mock_env_vars`: Complete environment variable setup
- `mock_missing_env_vars`: Missing environment variables

#### Mock Object Fixtures
- `mock_claude_client`: Mocked Claude Code SDK client
- `mock_console`: Mocked Rich console
- `mock_observer`: Mocked Watchdog Observer

### Using Fixtures
```python
def test_with_config(sample_config_data, temp_dir):
    """Example test using fixtures."""
    config = DropsConfig(**sample_config_data)
    assert len(config.drop_zones) == 1
    
    # temp_dir is available for file operations
    test_file = temp_dir / "test.txt"
    test_file.write_text("test content")
    assert test_file.exists()
```

## Writing New Tests

### Test Class Structure
```python
class TestNewFeature:
    """Tests for new feature functionality."""
    
    def test_basic_functionality(self):
        """Test basic feature operation."""
        # Arrange
        # Act
        # Assert
        pass
    
    def test_error_conditions(self):
        """Test error handling."""
        with pytest.raises(ExpectedError):
            # Code that should raise error
            pass
    
    @pytest.mark.asyncio
    async def test_async_operation(self):
        """Test async functionality."""
        result = await async_function()
        assert result is not None
```

### Mocking Guidelines
```python
from unittest.mock import Mock, patch, AsyncMock

# Mock external dependencies
@patch('sfs_agentic_drop_zone.external_dependency')
def test_with_mock(mock_external):
    mock_external.return_value = "mocked result"
    # Test code here
    mock_external.assert_called_once()

# Mock async operations
@patch('sfs_agentic_drop_zone.async_function')
async def test_async_mock(mock_async):
    mock_async.return_value = AsyncMock()
    # Test async code
```

### Test Data Management
```python
# Use fixtures for reusable test data
@pytest.fixture
def sample_data():
    return {
        "key": "value",
        "items": [1, 2, 3]
    }

# Parameterized tests for multiple scenarios
@pytest.mark.parametrize("input,expected", [
    ("input1", "output1"),
    ("input2", "output2"),
])
def test_multiple_cases(input, expected):
    assert process(input) == expected
```

## Current Test Status

### Fully Tested Components ✅
1. **Configuration Models**
   - `EventType` and `AgentType` enums
   - `DropZone` model with all validation
   - `DropsConfig` root configuration
   - YAML file loading and parsing
   - Edge cases and error conditions

2. **Environment Variables**
   - Required variable validation
   - Optional variable handling
   - Error messages and user guidance
   - .env file integration
   - Cross-platform compatibility

3. **Main Application**
   - Application initialization
   - Configuration loading
   - Directory expansion with wildcards
   - Error handling and recovery
   - Multi-zone configurations

### Partially Tested Components ⚠️
1. **Agent System** (test_agents.py)
   - Prompt building logic ✅
   - Agent routing ⚠️ (needs async test fixes)
   - Claude Code integration ⚠️ (complex mocking needed)
   - Gemini CLI integration ⚠️ (subprocess mocking needed)

2. **Event Handling** (test_event_handler.py)
   - File pattern matching ⚠️ (framework ready)
   - Event processing ⚠️ (needs integration)
   - Workflow orchestration ⚠️ (partial coverage)

3. **Integration Tests** (test_integration.py)
   - End-to-end workflows ⚠️ (framework ready)
   - Multi-component integration ⚠️ (needs completion)
   - Performance scenarios ⚠️ (planned)

### Not Yet Tested Components ❌
1. **Real-time File Monitoring**
   - Watchdog integration
   - Long-running processes
   - Resource management

2. **Error Recovery**
   - System resilience
   - Failure recovery procedures
   - Graceful degradation

## Test Maintenance

### Adding New Tests
1. **Identify Test Category**
   - Unit test for individual components
   - Integration test for component interactions
   - End-to-end test for complete workflows

2. **Create Test File**
   - Follow naming convention: `test_<component>.py`
   - Add to appropriate test class
   - Use descriptive test method names

3. **Write Test Implementation**
   - Follow Arrange-Act-Assert pattern
   - Use appropriate fixtures
   - Add proper documentation

4. **Update Documentation**
   - Update this document if adding new test categories
   - Document any new fixtures or utilities
   - Update coverage expectations

### Test Data Management
```bash
# Test data locations
tests/fixtures/configs/     # Configuration files
tests/fixtures/prompts/     # Prompt templates  
tests/fixtures/test_files/  # Sample processing files

# Adding new test data
1. Create files in appropriate fixtures/ subdirectory
2. Add fixture in conftest.py if widely used
3. Document fixture usage in test methods
```

### Coverage Maintenance
```bash
# Check current coverage
pytest --cov=sfs_agentic_drop_zone --cov-report=term-missing

# Identify missing coverage
open htmlcov/index.html

# Target coverage areas
1. Agent processing workflows
2. File event handling
3. Integration scenarios
4. Error conditions
```

## Troubleshooting

### Common Issues

#### Import Errors
```bash
# Issue: Cannot import module
# Solution: Check sys.path.append in test files
sys.path.append(str(Path(__file__).parent.parent))
```

#### Async Test Failures
```bash
# Issue: async tests not running
# Solution: Add @pytest.mark.asyncio decorator
@pytest.mark.asyncio
async def test_async_function():
    pass
```

#### Mock Setup Issues
```bash
# Issue: Mocks not working as expected
# Solution: Check patch target paths
# Use full module path: 'sfs_agentic_drop_zone.function_name'
```

#### Fixture Conflicts
```bash
# Issue: Fixture cleanup problems
# Solution: Use yield in fixtures for proper cleanup
@pytest.fixture
def setup_resource():
    resource = create_resource()
    yield resource
    cleanup_resource(resource)
```

### Test Environment Setup
```bash
# Fresh test environment
rm -rf .pytest_cache htmlcov
pip install -r requirements-test.txt

# Reset coverage data
coverage erase

# Run clean test suite
pytest --cov=sfs_agentic_drop_zone --cov-report=html -v
```

## Performance Considerations

### Test Execution Speed
- Current suite: 65 tests in 0.52 seconds
- Target: <2 seconds for full suite
- Use mocking to avoid expensive operations
- Parallelize independent tests when possible

### Resource Management
```python
# Proper cleanup in tests
def test_with_cleanup():
    resource = acquire_resource()
    try:
        # Test logic
        pass
    finally:
        release_resource(resource)
```

### Test Data Size
- Keep test files small (<1KB typically)
- Use generated data when possible
- Clean up temporary files in fixtures

## Future Enhancements

### Planned Test Additions
1. **Agent Integration Tests**
   - Complete Claude Code SDK integration
   - Gemini CLI subprocess testing
   - Error handling and recovery

2. **File System Event Tests**
   - Pattern matching comprehensive coverage
   - Real-time event processing
   - Multi-file concurrent handling

3. **Performance Tests**
   - Load testing with multiple files
   - Memory usage profiling
   - Concurrent processing validation

4. **Security Tests**
   - Input validation security
   - File permission handling
   - Environment variable security

### Test Infrastructure Improvements
1. **CI/CD Integration**
   - GitHub Actions workflow
   - Automated coverage reporting
   - Performance regression detection

2. **Test Data Management**
   - Automated test data generation
   - Version controlled test datasets
   - Test data validation

3. **Advanced Testing Features**
   - Property-based testing
   - Mutation testing
   - Contract testing

---

**Documentation Version:** 1.0  
**Last Updated:** 2025-09-17  
**Maintainer:** Test Suite Development Team  
**Coverage Goal:** 90%+ by next release