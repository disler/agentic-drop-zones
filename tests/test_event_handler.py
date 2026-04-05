"""Tests for file system event handling functionality."""

import pytest
import asyncio
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
from watchdog.events import FileSystemEvent

# Import the classes we're testing
import sys
sys.path.append(str(Path(__file__).parent.parent))

from sfs_agentic_drop_zone import (
    DropZoneHandler, DropZone, AgentType, EventType, Agents
)


class TestDropZoneHandler:
    """Tests for DropZoneHandler class."""
    
    def test_event_handler_initialization(self, sample_config_data):
        """Test DropZoneHandler initialization."""
        drop_zone = DropZone(**sample_config_data["drop_zones"][0])
        handler = DropZoneHandler(drop_zone)
        
        assert handler.drop_zone == drop_zone
        assert handler.drop_zone.name == "test_zone"

    def test_on_created_matching_pattern(self, sample_config_data, temp_dir):
        """Test on_created with file matching the pattern."""
        # Create drop zone that matches .txt files
        drop_zone_data = sample_config_data["drop_zones"][0]
        drop_zone_data["file_patterns"] = ["*.txt"]
        drop_zone = DropZone(**drop_zone_data)
        
        # Create test file
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")
        
        handler = DropZoneHandler(drop_zone)
        
        # Mock the agent processing
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console') as mock_console:
            
            # Create file system event
            event = Mock()
            event.src_path = str(test_file)
            event.is_directory = False
            
            handler.on_created(event)
            
            # Verify agent processing was called
            mock_run.assert_called_once()
            
            # Verify console output
            mock_console.print.assert_called()

    def test_on_created_non_matching_pattern(self, sample_config_data, temp_dir):
        """Test on_created with file not matching the pattern."""
        # Create drop zone that matches .txt files
        drop_zone_data = sample_config_data["drop_zones"][0] 
        drop_zone_data["file_patterns"] = ["*.txt"]
        drop_zone = DropZone(**drop_zone_data)
        
        # Create test file with different extension
        test_file = temp_dir / "test.md"
        test_file.write_text("test content")
        
        handler = DropZoneHandler(drop_zone)
        
        # Mock the agent processing
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console') as mock_console:
            
            # Create file system event
            event = Mock()
            event.src_path = str(test_file)
            event.is_directory = False
            
            handler.on_created(event)
            
            # Verify agent processing was NOT called
            mock_run.assert_not_called()

    def test_on_created_directory_ignored(self, sample_config_data, temp_dir):
        """Test on_created ignores directory events."""
        drop_zone = DropZone(**sample_config_data["drop_zones"][0])
        handler = DropZoneHandler(drop_zone)
        
        # Create directory
        test_dir = temp_dir / "test_directory"
        test_dir.mkdir()
        
        with patch('asyncio.run') as mock_run:
            # Create directory event
            event = Mock()
            event.src_path = str(test_dir)
            event.is_directory = True
            
            handler.on_created(event)
            
            # Verify agent processing was NOT called
            mock_run.assert_not_called()

    def test_on_modified_matching_pattern(self, sample_config_data, temp_dir):
        """Test on_modified with file matching the pattern."""
        # Create drop zone that responds to modified events
        drop_zone_data = sample_config_data["drop_zones"][0]
        drop_zone_data["events"] = ["modified"]
        drop_zone_data["file_patterns"] = ["*.txt"]
        drop_zone = DropZone(**drop_zone_data)
        
        # Create test file
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")
        
        handler = DropZoneHandler(drop_zone)
        
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console'):
            
            # Create file system event
            event = Mock()
            event.src_path = str(test_file)
            event.is_directory = False
            
            handler.on_modified(event)
            
            # Verify agent processing was called
            mock_run.assert_called_once()

    def test_on_deleted_matching_pattern(self, sample_config_data, temp_dir):
        """Test on_deleted with file matching the pattern."""
        # Create drop zone that responds to deleted events
        drop_zone_data = sample_config_data["drop_zones"][0]
        drop_zone_data["events"] = ["deleted"]
        drop_zone_data["file_patterns"] = ["*.txt"]
        drop_zone = DropZone(**drop_zone_data)
        
        handler = DropZoneHandler(drop_zone)
        
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console'):
            
            # Create file system event for deleted file
            event = Mock()
            event.src_path = str(temp_dir / "deleted_file.txt")
            event.is_directory = False
            
            handler.on_deleted(event)
            
            # Verify agent processing was called
            mock_run.assert_called_once()

    def test_on_moved_matching_pattern(self, sample_config_data, temp_dir):
        """Test on_moved with file matching the pattern."""
        # Create drop zone that responds to moved events
        drop_zone_data = sample_config_data["drop_zones"][0]
        drop_zone_data["events"] = ["moved"]
        drop_zone_data["file_patterns"] = ["*.txt"]
        drop_zone = DropZone(**drop_zone_data)
        
        handler = DropZoneHandler(drop_zone)
        
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console'):
            
            # Create file system event for moved file
            event = Mock()
            event.dest_path = str(temp_dir / "moved_file.txt")
            event.is_directory = False
            
            handler.on_moved(event)
            
            # Verify agent processing was called
            mock_run.assert_called_once()

    def test_multiple_file_patterns(self, sample_config_data, temp_dir):
        """Test event handler with multiple file patterns."""
        # Create drop zone with multiple patterns
        drop_zone_data = sample_config_data["drop_zones"][0]
        drop_zone_data["file_patterns"] = ["*.txt", "*.md", "*.py"]
        drop_zone = DropZone(**drop_zone_data)
        
        handler = DropZoneHandler(drop_zone)
        
        # Test files with different extensions
        test_files = [
            temp_dir / "test.txt",
            temp_dir / "document.md", 
            temp_dir / "script.py",
            temp_dir / "data.csv"  # Should not match
        ]
        
        for test_file in test_files[:3]:  # Only first 3 should match
            test_file.write_text("content")
        
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console'):
            
            for i, test_file in enumerate(test_files):
                mock_run.reset_mock()
                
                event = Mock()
                event.src_path = str(test_file)
                event.is_directory = False
                
                handler.on_created(event)
                
                if i < 3:  # First 3 files should match
                    mock_run.assert_called_once()
                else:  # Last file should not match
                    mock_run.assert_not_called()

    def test_complex_file_patterns(self, sample_config_data, temp_dir):
        """Test event handler with complex file patterns."""
        # Create drop zone with complex patterns
        drop_zone_data = sample_config_data["drop_zones"][0]
        drop_zone_data["file_patterns"] = ["data_*.csv", "report_*.txt", "*.json"]
        drop_zone = DropZone(**drop_zone_data)
        
        handler = DropZoneHandler(drop_zone)
        
        # Test files
        matching_files = [
            temp_dir / "data_2024.csv",
            temp_dir / "report_final.txt", 
            temp_dir / "config.json"
        ]
        
        non_matching_files = [
            temp_dir / "other.csv",
            temp_dir / "document.txt",
            temp_dir / "script.py"
        ]
        
        # Create all files
        for file in matching_files + non_matching_files:
            file.write_text("content")
        
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console'):
            
            # Test matching files
            for test_file in matching_files:
                mock_run.reset_mock()
                
                event = Mock()
                event.src_path = str(test_file)
                event.is_directory = False
                
                handler.on_created(event)
                mock_run.assert_called_once()
            
            # Test non-matching files
            for test_file in non_matching_files:
                mock_run.reset_mock()
                
                event = Mock()
                event.src_path = str(test_file)
                event.is_directory = False
                
                handler.on_created(event)
                mock_run.assert_not_called()

    def test_prompt_args_creation(self, sample_config_data, temp_dir):
        """Test that PromptArgs are created correctly."""
        drop_zone_data = sample_config_data["drop_zones"][0]
        drop_zone_data.update({
            "model": "sonnet",
            "mcp_server_file": "mcp.yaml",
            "color": "blue"
        })
        drop_zone = DropZone(**drop_zone_data)
        
        handler = DropZoneHandler(drop_zone)
        
        test_file = temp_dir / "test.txt"
        test_file.write_text("content")
        
        with patch('asyncio.run') as mock_run, \
             patch('sfs_agentic_drop_zone.console'), \
             patch.object(Agents, 'process_with_agent') as mock_process:
            
            mock_run.side_effect = lambda coro: asyncio.run(coro)
            
            event = Mock()
            event.src_path = str(test_file)
            event.is_directory = False
            
            handler.on_created(event)
            
            # Verify process_with_agent was called with correct arguments
            mock_process.assert_called_once()
            call_args = mock_process.call_args
            
            agent_type = call_args[0][0]
            prompt_args = call_args[0][1]
            
            assert agent_type == drop_zone.agent
            assert prompt_args.reusable_prompt == drop_zone.reusable_prompt
            assert prompt_args.file_path == str(test_file)
            assert prompt_args.model == drop_zone.model
            assert prompt_args.mcp_server_file == drop_zone.mcp_server_file
            assert prompt_args.zone_name == drop_zone.name
            assert prompt_args.zone_color == drop_zone.color

    def test_console_output_formatting(self, sample_config_data, temp_dir):
        """Test console output formatting for different zones."""
        colors = ["red", "blue", "green", "cyan", "yellow"]
        
        for color in colors:
            drop_zone_data = sample_config_data["drop_zones"][0].copy()
            drop_zone_data["color"] = color
            drop_zone_data["name"] = f"test_zone_{color}"
            drop_zone = DropZone(**drop_zone_data)
            
            handler = DropZoneHandler(drop_zone)
            
            test_file = temp_dir / "test.txt"
            test_file.write_text("content")
            
            with patch('asyncio.run'), \
                 patch('sfs_agentic_drop_zone.console') as mock_console:
                
                event = Mock()
                event.src_path = str(test_file)
                event.is_directory = False
                
                handler.on_created(event)
                
                # Verify console was called with zone information
                mock_console.print.assert_called()
                
                # Check that zone name and color information were included
                call_args = [call.args[0] for call in mock_console.print.call_args_list]
                zone_info_found = any(drop_zone_data["name"] in str(arg) for arg in call_args)
                assert zone_info_found


@pytest.mark.unit
class TestFilePatternMatching:
    """Tests for file pattern matching logic."""
    
    def test_simple_extension_patterns(self, sample_config_data, temp_dir):
        """Test simple file extension patterns."""
        patterns_and_files = [
            (["*.txt"], ["file.txt", "document.txt"], ["file.md", "script.py"]),
            (["*.py"], ["script.py", "module.py"], ["file.txt", "document.md"]),
            (["*.md"], ["README.md", "doc.md"], ["file.txt", "script.py"]),
            (["*.json"], ["config.json", "data.json"], ["file.txt", "script.py"])
        ]
        
        for patterns, matching_files, non_matching_files in patterns_and_files:
            drop_zone_data = sample_config_data["drop_zones"][0].copy()
            drop_zone_data["file_patterns"] = patterns
            drop_zone = DropZone(**drop_zone_data)
            
            handler = DropZoneHandler(drop_zone)
            
            # Test matching files
            for filename in matching_files:
                test_file = temp_dir / filename
                test_file.write_text("content")
                
                with patch('asyncio.run') as mock_run:
                    event = Mock()
                    event.src_path = str(test_file)
                    event.is_directory = False
                    
                    handler.on_created(event)
                    mock_run.assert_called_once()
                    
                test_file.unlink()  # Clean up
            
            # Test non-matching files
            for filename in non_matching_files:
                test_file = temp_dir / filename
                test_file.write_text("content")
                
                with patch('asyncio.run') as mock_run:
                    event = Mock()
                    event.src_path = str(test_file)
                    event.is_directory = False
                    
                    handler.on_created(event)
                    mock_run.assert_not_called()
                    
                test_file.unlink()  # Clean up

    def test_wildcard_patterns(self, sample_config_data, temp_dir):
        """Test wildcard file patterns."""
        patterns_and_tests = [
            (["data_*.csv"], ["data_2024.csv", "data_test.csv"], ["other.csv", "data.txt"]),
            (["test_*.py"], ["test_main.py", "test_utils.py"], ["main.py", "test.txt"]),
            (["*_report.txt"], ["daily_report.txt", "summary_report.txt"], ["report.txt", "daily.txt"])
        ]
        
        for patterns, matching_files, non_matching_files in patterns_and_tests:
            drop_zone_data = sample_config_data["drop_zones"][0].copy()
            drop_zone_data["file_patterns"] = patterns
            drop_zone = DropZone(**drop_zone_data)
            
            handler = DropZoneHandler(drop_zone)
            
            # Test matching files
            for filename in matching_files:
                test_file = temp_dir / filename
                test_file.write_text("content")
                
                with patch('asyncio.run') as mock_run:
                    event = Mock()
                    event.src_path = str(test_file)
                    event.is_directory = False
                    
                    handler.on_created(event)
                    mock_run.assert_called_once()
                    
                test_file.unlink()
            
            # Test non-matching files
            for filename in non_matching_files:
                test_file = temp_dir / filename
                test_file.write_text("content")
                
                with patch('asyncio.run') as mock_run:
                    event = Mock()
                    event.src_path = str(test_file)
                    event.is_directory = False
                    
                    handler.on_created(event)
                    mock_run.assert_not_called()
                    
                test_file.unlink()

    def test_multiple_patterns_matching(self, sample_config_data, temp_dir):
        """Test multiple patterns where file matches one of them."""
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["file_patterns"] = ["*.txt", "*.md", "data_*.csv"]
        drop_zone = DropZone(**drop_zone_data)
        
        handler = DropZoneHandler(drop_zone)
        
        # Files that match different patterns
        matching_files = [
            "document.txt",      # matches *.txt
            "README.md",         # matches *.md
            "data_2024.csv"      # matches data_*.csv
        ]
        
        for filename in matching_files:
            test_file = temp_dir / filename
            test_file.write_text("content")
            
            with patch('asyncio.run') as mock_run:
                event = Mock()
                event.src_path = str(test_file)
                event.is_directory = False
                
                handler.on_created(event)
                mock_run.assert_called_once()
                
            test_file.unlink()


@pytest.mark.integration 
class TestEventHandlerIntegration:
    """Integration tests for event handler with real agent processing."""
    
    @patch('sfs_agentic_drop_zone.Agents.process_with_agent')
    def test_full_event_processing_workflow(self, mock_process, sample_config_data, temp_dir, prompt_file_simple):
        """Test complete event processing workflow."""
        # Setup drop zone with real prompt file
        drop_zone_data = sample_config_data["drop_zones"][0].copy()
        drop_zone_data["reusable_prompt"] = str(prompt_file_simple)
        drop_zone = DropZone(**drop_zone_data)
        
        handler = DropZoneHandler(drop_zone)
        
        # Create test file
        test_file = temp_dir / "test.txt"
        test_file.write_text("Test content for processing")
        
        with patch('sfs_agentic_drop_zone.console'):
            # Create and trigger event
            event = Mock()
            event.src_path = str(test_file)
            event.is_directory = False
            
            handler.on_created(event)
            
            # Verify the full workflow was triggered
            mock_process.assert_called_once()
            
            # Verify correct arguments were passed
            call_args = mock_process.call_args[0]
            agent_type = call_args[0]
            prompt_args = call_args[1]
            
            assert agent_type == drop_zone.agent
            assert prompt_args.file_path == str(test_file)
            assert prompt_args.reusable_prompt == str(prompt_file_simple)