"""Tests for the main AgenticDropZone application class."""

import pytest
import yaml
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Import the classes we're testing
import sys
sys.path.append(str(Path(__file__).parent.parent))

from sfs_agentic_drop_zone import (
    AgenticDropZone, DropsConfig, DropZone
)


class TestAgenticDropZoneInit:
    """Tests for AgenticDropZone initialization."""
    
    def test_init_default_config_file(self):
        """Test initialization with default config file."""
        app = AgenticDropZone()
        
        assert app.config_file == Path("drops.yaml")
        assert app.config is None
        assert app.observers == []
        assert app.base_path == Path.cwd()

    def test_init_custom_config_file(self, temp_dir):
        """Test initialization with custom config file."""
        custom_config = temp_dir / "custom_drops.yaml"
        app = AgenticDropZone(config_file=custom_config)
        
        assert app.config_file == custom_config
        assert app.config is None
        assert app.observers == []
        assert app.base_path == Path.cwd()


class TestAgenticDropZoneLoadConfig:
    """Tests for configuration loading."""
    
    def test_load_config_success(self, config_file, sample_config_data):
        """Test successful configuration loading."""
        app = AgenticDropZone(config_file=config_file)
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            app.load_config()
        
        assert app.config is not None
        assert isinstance(app.config, DropsConfig)
        assert len(app.config.drop_zones) == 1
        assert app.config.drop_zones[0].name == "test_zone"
        
        # Verify console output
        mock_console.print.assert_called()

    def test_load_config_file_not_found(self, temp_dir):
        """Test loading non-existent config file."""
        non_existent_file = temp_dir / "missing.yaml"
        app = AgenticDropZone(config_file=non_existent_file)
        
        with pytest.raises(FileNotFoundError):
            app.load_config()

    def test_load_config_invalid_yaml(self, temp_dir):
        """Test loading invalid YAML configuration."""
        invalid_config = temp_dir / "invalid.yaml"
        invalid_config.write_text("""
drop_zones: [
  name: "test"
  invalid: yaml: syntax
""")
        
        app = AgenticDropZone(config_file=invalid_config)
        
        with pytest.raises(Exception):
            app.load_config()

    def test_load_config_invalid_schema(self, temp_dir):
        """Test loading YAML with invalid schema."""
        invalid_config = temp_dir / "invalid_schema.yaml"
        invalid_data = {
            "drop_zones": [{
                "name": "test"
                # Missing required fields
            }]
        }
        
        with open(invalid_config, 'w') as f:
            yaml.dump(invalid_data, f)
        
        app = AgenticDropZone(config_file=invalid_config)
        
        with pytest.raises(Exception):
            app.load_config()

    def test_load_config_empty_file(self, temp_dir):
        """Test loading empty config file."""
        empty_config = temp_dir / "empty.yaml"
        empty_config.write_text("")
        
        app = AgenticDropZone(config_file=empty_config)
        
        with pytest.raises(Exception):
            app.load_config()


class TestExpandZoneDirs:
    """Tests for directory expansion functionality."""
    
    def test_expand_zone_dirs_simple_directory(self, sample_config_data, zone_input_dir):
        """Test expanding simple directory path."""
        app = AgenticDropZone()
        app.base_path = zone_input_dir.parent
        
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = ["test_input"]
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console'):
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 1
        assert expanded_dirs[0] == zone_input_dir

    def test_expand_zone_dirs_wildcard_pattern(self, sample_config_data, multiple_zone_dirs):
        """Test expanding wildcard directory patterns."""
        app = AgenticDropZone()
        app.base_path = multiple_zone_dirs[0].parent
        
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = ["zone_*_input"]
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console'):
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 3
        for expected_dir in multiple_zone_dirs:
            assert expected_dir in expanded_dirs

    def test_expand_zone_dirs_no_wildcard_matches(self, sample_config_data, temp_dir):
        """Test expanding wildcard with no matches."""
        app = AgenticDropZone()
        app.base_path = temp_dir
        
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = ["nonexistent_*"]
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 0
        # Should log warning about no matches
        mock_console.print.assert_called()

    def test_expand_zone_dirs_nonexistent_directory(self, sample_config_data, temp_dir):
        """Test expanding non-existent directory without create flag."""
        app = AgenticDropZone()
        app.base_path = temp_dir
        
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = ["nonexistent_dir"]
        drop_zone_data["create_zone_dir_if_not_exists"] = False
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console'):
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 0

    def test_expand_zone_dirs_create_if_not_exists(self, sample_config_data, temp_dir):
        """Test creating directory when create_zone_dir_if_not_exists is True."""
        app = AgenticDropZone()
        app.base_path = temp_dir
        
        new_dir_name = "new_zone_dir"
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = [new_dir_name]
        drop_zone_data["create_zone_dir_if_not_exists"] = True
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 1
        created_dir = temp_dir / new_dir_name
        assert created_dir.exists()
        assert created_dir.is_dir()
        assert expanded_dirs[0] == created_dir
        
        # Should log directory creation
        mock_console.print.assert_called()

    def test_expand_zone_dirs_create_failure(self, sample_config_data, temp_dir):
        """Test handling directory creation failure."""
        app = AgenticDropZone()
        app.base_path = temp_dir
        
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = ["new_dir"]
        drop_zone_data["create_zone_dir_if_not_exists"] = True
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console') as mock_console, \
             patch.object(Path, 'mkdir', side_effect=PermissionError("Permission denied")):
            
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 0
        # Should log error
        mock_console.print.assert_called()

    def test_expand_zone_dirs_file_instead_of_directory(self, sample_config_data, temp_dir):
        """Test when zone_dir path exists but is a file, not directory."""
        app = AgenticDropZone()
        app.base_path = temp_dir
        
        # Create a file with the expected directory name
        file_path = temp_dir / "not_a_dir"
        file_path.write_text("this is a file")
        
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = ["not_a_dir"]
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 0
        # Should log warning
        mock_console.print.assert_called()

    def test_expand_zone_dirs_multiple_patterns(self, sample_config_data, temp_dir):
        """Test expanding multiple directory patterns."""
        app = AgenticDropZone()
        app.base_path = temp_dir
        
        # Create test directories
        (temp_dir / "input_1").mkdir()
        (temp_dir / "input_2").mkdir()
        (temp_dir / "specific_dir").mkdir()
        
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["zone_dirs"] = ["input_*", "specific_dir"]
        drop_zone = DropZone(**drop_zone_data)
        
        with patch('sfs_agentic_drop_zone.console'):
            expanded_dirs = app._expand_zone_dirs(drop_zone)
        
        assert len(expanded_dirs) == 3
        expected_dirs = [
            temp_dir / "input_1",
            temp_dir / "input_2", 
            temp_dir / "specific_dir"
        ]
        for expected_dir in expected_dirs:
            assert expected_dir in expanded_dirs


@pytest.mark.integration
class TestAgenticDropZoneIntegration:
    """Integration tests for AgenticDropZone."""
    
    @patch('watchdog.observers.Observer')
    def test_full_initialization_workflow(self, mock_observer_class, config_file, sample_config_data, zone_input_dir):
        """Test complete initialization workflow."""
        # Setup mock observer
        mock_observer = Mock()
        mock_observer_class.return_value = mock_observer
        
        app = AgenticDropZone(config_file=config_file)
        app.base_path = zone_input_dir.parent  # Set base path to temp directory
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        assert app.config is not None
        assert len(app.config.drop_zones) == 1

    @patch('watchdog.observers.Observer')
    def test_multiple_drop_zones_setup(self, mock_observer_class, temp_dir, complex_config_data):
        """Test setup with multiple drop zones."""
        # Create config file
        config_file = temp_dir / "complex_drops.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(complex_config_data, f)
        
        # Create zone directories
        (temp_dir / "specific_dir").mkdir()
        (temp_dir / "code_review").mkdir()
        
        # Setup mock observer
        mock_observer = Mock()
        mock_observer_class.return_value = mock_observer
        
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        assert app.config is not None
        assert len(app.config.drop_zones) == 2
        assert app.config.drop_zones[0].name == "claude_zone"
        assert app.config.drop_zones[1].name == "gemini_zone"


@pytest.mark.unit
class TestAgenticDropZoneEdgeCases:
    """Tests for edge cases and error conditions."""
    
    def test_config_file_permission_error(self, temp_dir):
        """Test handling file permission errors."""
        config_file = temp_dir / "restricted.yaml"
        config_file.write_text("""
drop_zones:
  - name: "test"
    file_patterns: ["*.txt"]
    reusable_prompt: "prompt.md"
    zone_dirs: ["input"]
""")
        
        app = AgenticDropZone(config_file=config_file)
        
        with patch('builtins.open', side_effect=PermissionError("Permission denied")):
            with pytest.raises(Exception):
                app.load_config()

    def test_yaml_parse_error(self, temp_dir):
        """Test handling YAML parsing errors."""
        config_file = temp_dir / "malformed.yaml"
        config_file.write_text("""
drop_zones: [
  - name: "test
    file_patterns: ["*.txt"
    # Malformed YAML
""")
        
        app = AgenticDropZone(config_file=config_file)
        
        with pytest.raises(Exception):
            app.load_config()

    def test_empty_drop_zones_list(self, temp_dir):
        """Test handling empty drop zones list."""
        config_file = temp_dir / "empty_zones.yaml"
        empty_config = {"drop_zones": []}
        
        with open(config_file, 'w') as f:
            yaml.dump(empty_config, f)
        
        app = AgenticDropZone(config_file=config_file)
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        assert app.config is not None
        assert len(app.config.drop_zones) == 0

    def test_base_path_modification(self, temp_dir, config_file):
        """Test modifying base path affects directory expansion."""
        app = AgenticDropZone(config_file=config_file)
        
        # Change base path
        new_base = temp_dir / "different_base"
        new_base.mkdir()
        app.base_path = new_base
        
        assert app.base_path == new_base

    def test_observers_list_initialization(self):
        """Test observers list is properly initialized."""
        app = AgenticDropZone()
        
        assert isinstance(app.observers, list)
        assert len(app.observers) == 0

    def test_config_reloading(self, temp_dir, sample_config_data):
        """Test reloading configuration multiple times."""
        config_file = temp_dir / "reload_test.yaml"
        
        # Initial config
        with open(config_file, 'w') as f:
            yaml.dump(sample_config_data, f)
        
        app = AgenticDropZone(config_file=config_file)
        
        with patch('sfs_agentic_drop_zone.console'):
            # Load config first time
            app.load_config()
            assert len(app.config.drop_zones) == 1
            
            # Modify config
            modified_config = {
                "drop_zones": [
                    sample_config_data["drop_zones"][0],
                    {
                        "name": "second_zone",
                        "file_patterns": ["*.py"],
                        "reusable_prompt": "prompt2.md",
                        "zone_dirs": ["input2"]
                    }
                ]
            }
            
            with open(config_file, 'w') as f:
                yaml.dump(modified_config, f)
            
            # Reload config
            app.load_config()
            assert len(app.config.drop_zones) == 2