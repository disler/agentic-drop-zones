"""Shared pytest fixtures for Agentic Drop Zone tests."""

import tempfile
import pytest
from pathlib import Path
from unittest.mock import Mock, AsyncMock
import yaml
import os


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def sample_config_data():
    """Sample configuration data for testing."""
    return {
        "drop_zones": [
            {
                "name": "test_zone",
                "file_patterns": ["*.txt"],
                "reusable_prompt": ".claude/commands/echo.md",
                "zone_dirs": ["test_input"],
                "events": ["created"],
                "agent": "claude_code",
                "model": "sonnet",
                "color": "cyan"
            }
        ]
    }


@pytest.fixture
def complex_config_data():
    """Complex configuration data with multiple zones."""
    return {
        "drop_zones": [
            {
                "name": "claude_zone",
                "file_patterns": ["*.md", "*.txt"],
                "reusable_prompt": ".claude/commands/analyze.md",
                "zone_dirs": ["*/input", "specific_dir"],
                "events": ["created", "modified"],
                "agent": "claude_code",
                "model": "sonnet",
                "color": "blue",
                "create_zone_dir_if_not_exists": True
            },
            {
                "name": "gemini_zone", 
                "file_patterns": ["*.py"],
                "reusable_prompt": ".claude/commands/review.md",
                "zone_dirs": ["code_review"],
                "events": ["created"],
                "agent": "gemini_cli",
                "color": "green"
            }
        ]
    }


@pytest.fixture
def config_file(temp_dir, sample_config_data):
    """Create a temporary config file."""
    config_path = temp_dir / "drops.yaml"
    with open(config_path, 'w') as f:
        yaml.dump(sample_config_data, f)
    return config_path


@pytest.fixture
def prompt_file_simple(temp_dir):
    """Create a simple prompt file."""
    prompt_path = temp_dir / "simple.md"
    prompt_path.write_text("Process this file: [[FILE_PATH]]")
    return prompt_path


@pytest.fixture
def prompt_file_complex(temp_dir):
    """Create a complex prompt file."""
    prompt_path = temp_dir / "complex.md"
    content = """# File Analysis

Please analyze the file at [[FILE_PATH]] and provide:

1. File type detection
2. Content summary  
3. Processing recommendations

File path: [[FILE_PATH]]
"""
    prompt_path.write_text(content)
    return prompt_path


@pytest.fixture
def test_file_txt(temp_dir):
    """Create a test text file."""
    test_path = temp_dir / "test.txt"
    test_path.write_text("This is a test file for processing.")
    return test_path


@pytest.fixture
def test_file_md(temp_dir):
    """Create a test markdown file."""
    test_path = temp_dir / "test.md"
    test_path.write_text("# Test Markdown\n\nThis is a test markdown file.")
    return test_path


@pytest.fixture
def mock_claude_client():
    """Mock Claude Code SDK client."""
    client = AsyncMock()
    client.chat = AsyncMock()
    return client


@pytest.fixture
def mock_console():
    """Mock Rich console."""
    console = Mock()
    console.print = Mock()
    return console


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Set up mock environment variables."""
    env_vars = {
        "ANTHROPIC_API_KEY": "test_api_key",
        "CLAUDE_CODE_PATH": "/usr/local/bin/claude",
        "REPLICATE_API_TOKEN": "test_replicate_token"
    }
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    return env_vars


@pytest.fixture
def mock_missing_env_vars(monkeypatch):
    """Remove required environment variables."""
    env_vars_to_remove = [
        "ANTHROPIC_API_KEY",
        "CLAUDE_CODE_PATH", 
        "REPLICATE_API_TOKEN"
    ]
    for var in env_vars_to_remove:
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def zone_input_dir(temp_dir):
    """Create a zone input directory with test files."""
    input_dir = temp_dir / "test_input"
    input_dir.mkdir()
    
    # Create test files
    (input_dir / "sample.txt").write_text("Sample content")
    (input_dir / "document.md").write_text("# Document\n\nContent here")
    (input_dir / "script.py").write_text("print('Hello, World!')")
    
    return input_dir


@pytest.fixture
def multiple_zone_dirs(temp_dir):
    """Create multiple zone directories for testing wildcards."""
    dirs = []
    for i in range(3):
        zone_dir = temp_dir / f"zone_{i}_input"
        zone_dir.mkdir()
        (zone_dir / f"test_{i}.txt").write_text(f"Content {i}")
        dirs.append(zone_dir)
    return dirs


@pytest.fixture
def mock_observer():
    """Mock watchdog Observer."""
    observer = Mock()
    observer.start = Mock()
    observer.stop = Mock()
    observer.join = Mock()
    observer.schedule = Mock()
    return observer