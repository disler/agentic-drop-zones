"""Tests for configuration models and validation."""

import pytest
import yaml
from pathlib import Path
from pydantic import ValidationError

# Import the classes we're testing - adjust imports based on actual structure
import sys
sys.path.append(str(Path(__file__).parent.parent))

from sfs_agentic_drop_zone import (
    DropsConfig, DropZone, EventType, AgentType
)


class TestEventType:
    """Tests for EventType enum."""
    
    def test_event_type_values(self):
        """Test that EventType has correct values."""
        assert EventType.CREATED == "created"
        assert EventType.MODIFIED == "modified"
        assert EventType.DELETED == "deleted"
        assert EventType.MOVED == "moved"


class TestAgentType:
    """Tests for AgentType enum."""
    
    def test_agent_type_values(self):
        """Test that AgentType has correct values."""
        assert AgentType.CLAUDE_CODE == "claude_code"
        assert AgentType.GEMINI_CLI == "gemini_cli"
        assert AgentType.CODEX_CLI == "codex_cli"


class TestDropZone:
    """Tests for DropZone configuration model."""
    
    def test_drop_zone_minimal_config(self):
        """Test DropZone with minimal required fields."""
        config_data = {
            "name": "test_zone",
            "file_patterns": ["*.txt"],
            "reusable_prompt": ".claude/commands/echo.md",
            "zone_dirs": ["test_input"]
        }
        
        zone = DropZone(**config_data)
        
        assert zone.name == "test_zone"
        assert zone.file_patterns == ["*.txt"]
        assert zone.reusable_prompt == ".claude/commands/echo.md"
        assert zone.zone_dirs == ["test_input"]
        assert zone.events == [EventType.CREATED]  # default
        assert zone.agent == AgentType.CLAUDE_CODE  # default
        assert zone.model == "sonnet"  # default
        assert zone.color == "cyan"  # default
        assert zone.create_zone_dir_if_not_exists is False  # default

    def test_drop_zone_full_config(self):
        """Test DropZone with all fields specified."""
        config_data = {
            "name": "full_zone",
            "file_patterns": ["*.md", "*.txt"],
            "reusable_prompt": ".claude/commands/analyze.md",
            "zone_dirs": ["input", "*/data"],
            "events": ["created", "modified"],
            "agent": "gemini_cli",
            "model": "gemini-pro",
            "mcp_server_file": "mcp_config.yaml",
            "color": "blue",
            "create_zone_dir_if_not_exists": True
        }
        
        zone = DropZone(**config_data)
        
        assert zone.name == "full_zone"
        assert zone.file_patterns == ["*.md", "*.txt"]
        assert zone.reusable_prompt == ".claude/commands/analyze.md"
        assert zone.zone_dirs == ["input", "*/data"]
        assert zone.events == [EventType.CREATED, EventType.MODIFIED]
        assert zone.agent == AgentType.GEMINI_CLI
        assert zone.model == "gemini-pro"
        assert zone.mcp_server_file == "mcp_config.yaml"
        assert zone.color == "blue"
        assert zone.create_zone_dir_if_not_exists is True

    def test_drop_zone_missing_required_fields(self):
        """Test DropZone validation with missing required fields."""
        # Missing name
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                file_patterns=["*.txt"],
                reusable_prompt="prompt.md",
                zone_dirs=["input"]
            )
        assert "name" in str(exc_info.value)

        # Missing file_patterns
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                name="test",
                reusable_prompt="prompt.md",
                zone_dirs=["input"]
            )
        assert "file_patterns" in str(exc_info.value)

        # Missing reusable_prompt
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                name="test",
                file_patterns=["*.txt"],
                zone_dirs=["input"]
            )
        assert "reusable_prompt" in str(exc_info.value)

        # Missing zone_dirs
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                name="test",
                file_patterns=["*.txt"],
                reusable_prompt="prompt.md"
            )
        assert "zone_dirs" in str(exc_info.value)

    def test_zone_dirs_validation_empty_list(self):
        """Test that empty zone_dirs raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                name="test",
                file_patterns=["*.txt"],
                reusable_prompt="prompt.md",
                zone_dirs=[]
            )
        assert "zone_dirs must contain at least one directory" in str(exc_info.value)

    def test_events_validation_empty_list(self):
        """Test that empty events list raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                name="test",
                file_patterns=["*.txt"],
                reusable_prompt="prompt.md",
                zone_dirs=["input"],
                events=[]
            )
        assert "events must contain at least one event type" in str(exc_info.value)

    def test_invalid_agent_type(self):
        """Test validation with invalid agent type."""
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                name="test",
                file_patterns=["*.txt"],
                reusable_prompt="prompt.md",
                zone_dirs=["input"],
                agent="invalid_agent"
            )
        assert "agent" in str(exc_info.value)

    def test_invalid_event_type(self):
        """Test validation with invalid event type."""
        with pytest.raises(ValidationError) as exc_info:
            DropZone(
                name="test",
                file_patterns=["*.txt"],
                reusable_prompt="prompt.md",
                zone_dirs=["input"],
                events=["invalid_event"]
            )
        assert "events" in str(exc_info.value)


class TestDropsConfig:
    """Tests for DropsConfig root configuration."""
    
    def test_drops_config_single_zone(self, sample_config_data):
        """Test DropsConfig with single drop zone."""
        config = DropsConfig(**sample_config_data)
        
        assert len(config.drop_zones) == 1
        assert config.drop_zones[0].name == "test_zone"

    def test_drops_config_multiple_zones(self, complex_config_data):
        """Test DropsConfig with multiple drop zones."""
        config = DropsConfig(**complex_config_data)
        
        assert len(config.drop_zones) == 2
        assert config.drop_zones[0].name == "claude_zone"
        assert config.drop_zones[1].name == "gemini_zone"

    def test_drops_config_empty_zones(self):
        """Test DropsConfig with empty drop zones list."""
        config = DropsConfig(drop_zones=[])
        assert len(config.drop_zones) == 0

    def test_drops_config_missing_drop_zones(self):
        """Test DropsConfig validation without drop_zones field."""
        with pytest.raises(ValidationError) as exc_info:
            DropsConfig()
        assert "drop_zones" in str(exc_info.value)


class TestConfigFileLoading:
    """Tests for loading configuration from YAML files."""
    
    def test_load_valid_yaml_config(self, config_file, sample_config_data):
        """Test loading valid YAML configuration."""
        with open(config_file, 'r') as f:
            data = yaml.safe_load(f)
        
        config = DropsConfig(**data)
        assert len(config.drop_zones) == 1
        assert config.drop_zones[0].name == sample_config_data["drop_zones"][0]["name"]

    def test_load_invalid_yaml_config(self, temp_dir):
        """Test loading invalid YAML configuration."""
        config_path = temp_dir / "invalid.yaml"
        config_path.write_text("""
drop_zones:
  - name: "test"
    # Missing required fields
""")
        
        with open(config_path, 'r') as f:
            data = yaml.safe_load(f)
        
        with pytest.raises(ValidationError):
            DropsConfig(**data)

    def test_load_malformed_yaml(self, temp_dir):
        """Test loading malformed YAML file."""
        config_path = temp_dir / "malformed.yaml"
        config_path.write_text("""
drop_zones: [
  name: "test"
  invalid: yaml: syntax
""")
        
        with pytest.raises(yaml.YAMLError):
            with open(config_path, 'r') as f:
                yaml.safe_load(f)

    def test_load_nonexistent_config_file(self, temp_dir):
        """Test loading non-existent configuration file."""
        config_path = temp_dir / "nonexistent.yaml"
        
        with pytest.raises(FileNotFoundError):
            with open(config_path, 'r') as f:
                yaml.safe_load(f)


@pytest.mark.unit
class TestConfigValidationEdgeCases:
    """Test edge cases in configuration validation."""
    
    def test_zone_dirs_single_item(self):
        """Test zone_dirs with single directory."""
        zone = DropZone(
            name="test",
            file_patterns=["*.txt"],
            reusable_prompt="prompt.md",
            zone_dirs=["single_dir"]
        )
        assert zone.zone_dirs == ["single_dir"]

    def test_file_patterns_single_item(self):
        """Test file_patterns with single pattern."""
        zone = DropZone(
            name="test",
            file_patterns=["*.txt"],
            reusable_prompt="prompt.md",
            zone_dirs=["input"]
        )
        assert zone.file_patterns == ["*.txt"]

    def test_file_patterns_multiple_items(self):
        """Test file_patterns with multiple patterns."""
        patterns = ["*.txt", "*.md", "*.py", "data_*.csv"]
        zone = DropZone(
            name="test",
            file_patterns=patterns,
            reusable_prompt="prompt.md",
            zone_dirs=["input"]
        )
        assert zone.file_patterns == patterns

    def test_zone_dirs_with_wildcards(self):
        """Test zone_dirs with wildcard patterns."""
        dirs = ["*/input", "data_*", "specific_dir"]
        zone = DropZone(
            name="test",
            file_patterns=["*.txt"],
            reusable_prompt="prompt.md",
            zone_dirs=dirs
        )
        assert zone.zone_dirs == dirs

    def test_events_all_types(self):
        """Test events with all supported event types."""
        all_events = ["created", "modified", "deleted", "moved"]
        zone = DropZone(
            name="test",
            file_patterns=["*.txt"],
            reusable_prompt="prompt.md",
            zone_dirs=["input"],
            events=all_events
        )
        assert len(zone.events) == 4
        assert EventType.CREATED in zone.events
        assert EventType.MODIFIED in zone.events
        assert EventType.DELETED in zone.events
        assert EventType.MOVED in zone.events

    def test_model_none_value(self):
        """Test model field with None value."""
        zone = DropZone(
            name="test",
            file_patterns=["*.txt"],
            reusable_prompt="prompt.md",
            zone_dirs=["input"],
            model=None
        )
        assert zone.model is None

    def test_mcp_server_file_none_value(self):
        """Test mcp_server_file field with None value."""
        zone = DropZone(
            name="test",
            file_patterns=["*.txt"],
            reusable_prompt="prompt.md",
            zone_dirs=["input"],
            mcp_server_file=None
        )
        assert zone.mcp_server_file is None

    def test_color_custom_values(self):
        """Test color field with various valid colors."""
        colors = ["red", "blue", "green", "cyan", "yellow", "magenta", "white", "black"]
        
        for color in colors:
            zone = DropZone(
                name="test",
                file_patterns=["*.txt"],
                reusable_prompt="prompt.md",
                zone_dirs=["input"],
                color=color
            )
            assert zone.color == color