"""Integration tests for complete Agentic Drop Zone workflows."""

import pytest
import asyncio
import yaml
import time
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock, MagicMock

# Import the classes we're testing
import sys
sys.path.append(str(Path(__file__).parent.parent))

from sfs_agentic_drop_zone import (
    AgenticDropZone, DropZone, DropZoneHandler, Agents, PromptArgs, AgentType
)


@pytest.mark.integration
class TestEndToEndWorkflows:
    """End-to-end integration tests for complete workflows."""
    
    @patch('sfs_agentic_drop_zone.Agents.process_with_agent')
    def test_complete_file_processing_workflow(self, mock_process, temp_dir, prompt_file_simple):
        """Test complete workflow from file creation to agent processing."""
        # Create configuration
        config_data = {
            "drop_zones": [{
                "name": "integration_test_zone",
                "file_patterns": ["*.txt"],
                "reusable_prompt": str(prompt_file_simple),
                "zone_dirs": ["test_input"],
                "agent": "claude_code",
                "model": "sonnet",
                "color": "blue"
            }]
        }
        
        config_file = temp_dir / "integration_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Create zone directory
        zone_dir = temp_dir / "test_input"
        zone_dir.mkdir()
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        # Create event handler
        drop_zone = app.config.drop_zones[0]
        handler = DropZoneHandler(drop_zone)
        
        # Create and process test file
        test_file = zone_dir / "integration_test.txt"
        test_file.write_text("This is an integration test file.")
        
        # Simulate file creation event
        event = Mock()
        event.src_path = str(test_file)
        event.is_directory = False
        
        with patch('sfs_agentic_drop_zone.console'):
            handler.on_created(event)
        
        # Verify agent was called with correct arguments
        mock_process.assert_called_once()
        call_args = mock_process.call_args[0]
        
        agent_type = call_args[0]
        prompt_args = call_args[1]
        
        assert agent_type == AgentType.CLAUDE_CODE
        assert prompt_args.reusable_prompt == str(prompt_file_simple)
        assert prompt_args.file_path == str(test_file)
        assert prompt_args.model == "sonnet"
        assert prompt_args.zone_name == "integration_test_zone"
        assert prompt_args.zone_color == "blue"

    @patch('sfs_agentic_drop_zone.Agents.process_with_agent')
    def test_multiple_zones_different_agents(self, mock_process, temp_dir, prompt_file_simple, prompt_file_complex):
        """Test multiple drop zones with different agents processing different files."""
        # Create configuration with multiple zones
        config_data = {
            "drop_zones": [
                {
                    "name": "claude_zone",
                    "file_patterns": ["*.txt"],
                    "reusable_prompt": str(prompt_file_simple),
                    "zone_dirs": ["claude_input"],
                    "agent": "claude_code",
                    "model": "sonnet"
                },
                {
                    "name": "gemini_zone",
                    "file_patterns": ["*.md"],
                    "reusable_prompt": str(prompt_file_complex),
                    "zone_dirs": ["gemini_input"],
                    "agent": "gemini_cli"
                }
            ]
        }
        
        config_file = temp_dir / "multi_zone_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Create zone directories
        claude_dir = temp_dir / "claude_input"
        gemini_dir = temp_dir / "gemini_input"
        claude_dir.mkdir()
        gemini_dir.mkdir()
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        # Create event handlers for each zone
        claude_handler = DropZoneHandler(app.config.drop_zones[0])
        gemini_handler = DropZoneHandler(app.config.drop_zones[1])
        
        # Create test files
        claude_file = claude_dir / "test.txt"
        gemini_file = gemini_dir / "test.md"
        claude_file.write_text("Text file for Claude")
        gemini_file.write_text("# Markdown file for Gemini")
        
        # Process files through their respective handlers
        with patch('sfs_agentic_drop_zone.console'):
            # Process Claude file
            claude_event = Mock()
            claude_event.src_path = str(claude_file)
            claude_event.is_directory = False
            claude_handler.on_created(claude_event)
            
            # Process Gemini file
            gemini_event = Mock()
            gemini_event.src_path = str(gemini_file)
            gemini_event.is_directory = False
            gemini_handler.on_created(gemini_event)
        
        # Verify both agents were called
        assert mock_process.call_count == 2
        
        # Check call details
        calls = mock_process.call_args_list
        
        # First call should be Claude
        claude_call = calls[0][0]
        assert claude_call[0] == AgentType.CLAUDE_CODE
        assert claude_call[1].file_path == str(claude_file)
        
        # Second call should be Gemini
        gemini_call = calls[1][0]
        assert gemini_call[0] == AgentType.GEMINI_CLI
        assert gemini_call[1].file_path == str(gemini_file)

    def test_wildcard_directory_expansion_integration(self, temp_dir, prompt_file_simple):
        """Test integration with wildcard directory expansion."""
        # Create multiple directories matching wildcard pattern
        input_dirs = []
        for i in range(3):
            input_dir = temp_dir / f"input_{i}"
            input_dir.mkdir()
            input_dirs.append(input_dir)
        
        # Create configuration with wildcard pattern
        config_data = {
            "drop_zones": [{
                "name": "wildcard_zone",
                "file_patterns": ["*.txt"],
                "reusable_prompt": str(prompt_file_simple),
                "zone_dirs": ["input_*"],
                "agent": "claude_code"
            }]
        }
        
        config_file = temp_dir / "wildcard_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            app.load_config()
            expanded_dirs = app._expand_zone_dirs(app.config.drop_zones[0])
        
        # Verify all matching directories were found
        assert len(expanded_dirs) == 3
        for expected_dir in input_dirs:
            assert expected_dir in expanded_dirs

    def test_directory_creation_integration(self, temp_dir, prompt_file_simple):
        """Test integration with automatic directory creation."""
        # Create configuration with non-existent directory and creation flag
        config_data = {
            "drop_zones": [{
                "name": "creation_zone",
                "file_patterns": ["*.txt"],
                "reusable_prompt": str(prompt_file_simple),
                "zone_dirs": ["auto_created_dir"],
                "agent": "claude_code",
                "create_zone_dir_if_not_exists": True
            }]
        }
        
        config_file = temp_dir / "creation_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Verify directory doesn't exist initially
        target_dir = temp_dir / "auto_created_dir"
        assert not target_dir.exists()
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
            expanded_dirs = app._expand_zone_dirs(app.config.drop_zones[0])
        
        # Verify directory was created
        assert target_dir.exists()
        assert target_dir.is_dir()
        assert len(expanded_dirs) == 1
        assert expanded_dirs[0] == target_dir

    @patch('sfs_agentic_drop_zone.ClaudeSDKClient')
    @patch('sfs_agentic_drop_zone.console')
    @pytest.mark.asyncio
    async def test_claude_agent_integration(self, mock_console, mock_client_class, prompt_file_simple, test_file_txt):
        """Test integration with Claude Code agent."""
        # Setup mock client
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        
        # Setup streaming response
        mock_response = AsyncMock()
        mock_response.__aiter__ = AsyncMock(return_value=iter([
            "Processing file...",
            "Analysis complete.",
            "Results: File processed successfully."
        ]))
        mock_client.chat.return_value = mock_response
        
        # Create prompt args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path=str(test_file_txt),
            model="sonnet"
        )
        
        # Execute Claude agent
        await Agents.prompt_claude_code(args)
        
        # Verify client interactions
        mock_client_class.assert_called_once()
        mock_client.chat.assert_called_once()
        
        # Verify console output was called for streaming
        assert mock_console.print.call_count > 0

    @patch('subprocess.run')
    @patch('sfs_agentic_drop_zone.console')
    @pytest.mark.asyncio
    async def test_gemini_agent_integration(self, mock_console, mock_subprocess, prompt_file_complex, test_file_md):
        """Test integration with Gemini CLI agent."""
        # Setup subprocess mock
        mock_result = Mock()
        mock_result.stdout = "Gemini analysis results:\nFile type: Markdown\nContent summary: Test document"
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        # Create prompt args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_complex),
            file_path=str(test_file_md)
        )
        
        # Execute Gemini agent
        await Agents.prompt_gemini_cli(args)
        
        # Verify subprocess was called with correct command structure
        mock_subprocess.assert_called_once()
        
        # Verify console output
        assert mock_console.print.call_count > 0

    def test_error_handling_integration(self, temp_dir, prompt_file_simple):
        """Test error handling across integrated components."""
        # Test configuration loading error
        non_existent_config = temp_dir / "missing.yaml"
        app = AgenticDropZone(config_file=non_existent_config)
        
        with pytest.raises(FileNotFoundError):
            app.load_config()
        
        # Test prompt file missing error
        missing_prompt = temp_dir / "missing_prompt.md"
        
        with pytest.raises(FileNotFoundError):
            Agents.build_prompt(str(missing_prompt), "/path/to/file.txt")

    @patch('sfs_agentic_drop_zone.Agents.process_with_agent')
    def test_file_pattern_filtering_integration(self, mock_process, temp_dir, prompt_file_simple):
        """Test integration of file pattern filtering across the system."""
        # Create configuration with specific patterns
        config_data = {
            "drop_zones": [{
                "name": "pattern_zone",
                "file_patterns": ["data_*.csv", "report_*.txt"],
                "reusable_prompt": str(prompt_file_simple),
                "zone_dirs": ["pattern_input"],
                "agent": "claude_code"
            }]
        }
        
        config_file = temp_dir / "pattern_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Create zone directory and test files
        zone_dir = temp_dir / "pattern_input"
        zone_dir.mkdir()
        
        # Files that should match
        matching_files = [
            zone_dir / "data_2024.csv",
            zone_dir / "report_final.txt"
        ]
        
        # Files that should not match
        non_matching_files = [
            zone_dir / "other.csv",
            zone_dir / "document.txt",
            zone_dir / "data.txt"
        ]
        
        # Create all files
        for file in matching_files + non_matching_files:
            file.write_text("test content")
        
        # Initialize application and handler
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        handler = DropZoneHandler(app.config.drop_zones[0])
        
        # Test each file
        with patch('sfs_agentic_drop_zone.console'):
            for test_file in matching_files + non_matching_files:
                mock_process.reset_mock()
                
                event = Mock()
                event.src_path = str(test_file)
                event.is_directory = False
                
                handler.on_created(event)
                
                if test_file in matching_files:
                    mock_process.assert_called_once()
                else:
                    mock_process.assert_not_called()


@pytest.mark.integration
@pytest.mark.slow
class TestPerformanceIntegration:
    """Performance-focused integration tests."""
    
    @patch('sfs_agentic_drop_zone.Agents.process_with_agent')
    def test_multiple_file_processing_performance(self, mock_process, temp_dir, prompt_file_simple):
        """Test performance with multiple files processed rapidly."""
        # Create configuration
        config_data = {
            "drop_zones": [{
                "name": "perf_zone",
                "file_patterns": ["*.txt"],
                "reusable_prompt": str(prompt_file_simple),
                "zone_dirs": ["perf_input"],
                "agent": "claude_code"
            }]
        }
        
        config_file = temp_dir / "perf_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Create zone directory
        zone_dir = temp_dir / "perf_input"
        zone_dir.mkdir()
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        handler = DropZoneHandler(app.config.drop_zones[0])
        
        # Create and process multiple files rapidly
        num_files = 50
        start_time = time.time()
        
        with patch('sfs_agentic_drop_zone.console'):
            for i in range(num_files):
                test_file = zone_dir / f"perf_test_{i}.txt"
                test_file.write_text(f"Performance test file {i}")
                
                event = Mock()
                event.src_path = str(test_file)
                event.is_directory = False
                
                handler.on_created(event)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Verify all files were processed
        assert mock_process.call_count == num_files
        
        # Performance assertion (should process files quickly)
        # This is a reasonable expectation for mocked processing
        assert processing_time < 5.0  # Should complete within 5 seconds
        
        print(f"Processed {num_files} files in {processing_time:.2f} seconds")
        print(f"Average time per file: {(processing_time / num_files) * 1000:.2f} ms")

    def test_large_file_handling_integration(self, temp_dir, prompt_file_simple):
        """Test integration with larger files."""
        # Create large content
        large_content = "Large file content. " * 10000  # ~200KB of text
        
        # Create configuration
        config_data = {
            "drop_zones": [{
                "name": "large_file_zone", 
                "file_patterns": ["*.txt"],
                "reusable_prompt": str(prompt_file_simple),
                "zone_dirs": ["large_input"],
                "agent": "claude_code"
            }]
        }
        
        config_file = temp_dir / "large_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Create zone directory and large file
        zone_dir = temp_dir / "large_input"
        zone_dir.mkdir()
        large_file = zone_dir / "large_test.txt"
        large_file.write_text(large_content)
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        # Test that prompt building handles large files
        start_time = time.time()
        built_prompt = Agents.build_prompt(str(prompt_file_simple), str(large_file))
        end_time = time.time()
        
        # Should complete quickly even with large file path
        assert end_time - start_time < 1.0
        assert str(large_file) in built_prompt


@pytest.mark.integration
class TestRealWorldScenarios:
    """Tests simulating real-world usage scenarios."""
    
    @patch('sfs_agentic_drop_zone.Agents.process_with_agent')
    def test_document_processing_workflow(self, mock_process, temp_dir):
        """Test a realistic document processing workflow."""
        # Create prompts for different document types
        analyze_prompt = temp_dir / "analyze_document.md"
        analyze_prompt.write_text("""
# Document Analysis

Please analyze the document at [[FILE_PATH]] and provide:

1. Document type identification
2. Key topics and themes
3. Summary of main points
4. Recommendations for action
""")
        
        # Create configuration for document processing
        config_data = {
            "drop_zones": [
                {
                    "name": "document_analyzer",
                    "file_patterns": ["*.pdf", "*.docx", "*.txt", "*.md"],
                    "reusable_prompt": str(analyze_prompt),
                    "zone_dirs": ["documents/inbox"],
                    "agent": "claude_code",
                    "model": "sonnet",
                    "color": "blue",
                    "create_zone_dir_if_not_exists": True
                }
            ]
        }
        
        config_file = temp_dir / "document_workflow.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
            expanded_dirs = app._expand_zone_dirs(app.config.drop_zones[0])
        
        # Verify directory was created
        inbox_dir = temp_dir / "documents" / "inbox"
        assert inbox_dir.exists()
        assert len(expanded_dirs) == 1
        
        # Create sample documents
        documents = [
            (inbox_dir / "report.pdf", "PDF report content"),
            (inbox_dir / "meeting_notes.txt", "Meeting notes from today's discussion"),
            (inbox_dir / "project_spec.md", "# Project Specification\n\nDetailed requirements")
        ]
        
        for doc_path, content in documents:
            doc_path.write_text(content)
        
        # Process documents
        handler = DropZoneHandler(app.config.drop_zones[0])
        
        with patch('sfs_agentic_drop_zone.console'):
            for doc_path, _ in documents:
                event = Mock()
                event.src_path = str(doc_path)
                event.is_directory = False
                
                handler.on_created(event)
        
        # Verify all documents were processed
        assert mock_process.call_count == len(documents)
        
        # Verify correct arguments for each document
        for i, (doc_path, _) in enumerate(documents):
            call_args = mock_process.call_args_list[i][0]
            assert call_args[0] == AgentType.CLAUDE_CODE
            assert call_args[1].file_path == str(doc_path)
            assert call_args[1].model == "sonnet"

    @patch('sfs_agentic_drop_zone.Agents.process_with_agent')
    def test_code_review_workflow(self, mock_process, temp_dir):
        """Test a realistic code review workflow."""
        # Create code review prompt
        review_prompt = temp_dir / "code_review.md"
        review_prompt.write_text("""
# Code Review

Please review the code file at [[FILE_PATH]] and provide:

1. Code quality assessment
2. Potential bugs or issues
3. Performance considerations
4. Security concerns
5. Suggestions for improvement
6. Adherence to best practices
""")
        
        # Create configuration for code review
        config_data = {
            "drop_zones": [
                {
                    "name": "code_reviewer",
                    "file_patterns": ["*.py", "*.js", "*.ts", "*.java", "*.cpp", "*.c"],
                    "reusable_prompt": str(review_prompt),
                    "zone_dirs": ["code_review/*/src", "code_review/pull_requests"],
                    "events": ["created", "modified"],
                    "agent": "gemini_cli",
                    "color": "green",
                    "create_zone_dir_if_not_exists": True
                }
            ]
        }
        
        config_file = temp_dir / "code_review_workflow.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        # Create directory structure
        (temp_dir / "code_review" / "project_a" / "src").mkdir(parents=True)
        (temp_dir / "code_review" / "project_b" / "src").mkdir(parents=True)
        (temp_dir / "code_review" / "pull_requests").mkdir(parents=True)
        
        # Initialize application
        app = AgenticDropZone(config_file=config_file)
        app.base_path = temp_dir
        
        with patch('sfs_agentic_drop_zone.console'):
            app.load_config()
        
        # Create sample code files
        code_files = [
            (temp_dir / "code_review" / "project_a" / "src" / "main.py", "#!/usr/bin/env python3\nprint('Hello, World!')"),
            (temp_dir / "code_review" / "project_b" / "src" / "utils.js", "function hello() { console.log('Hello'); }"),
            (temp_dir / "code_review" / "pull_requests" / "feature.py", "def feature(): pass")
        ]
        
        for code_path, content in code_files:
            code_path.write_text(content)
        
        # Process code files
        handler = DropZoneHandler(app.config.drop_zones[0])
        
        with patch('sfs_agentic_drop_zone.console'):
            for code_path, _ in code_files:
                event = Mock()
                event.src_path = str(code_path)
                event.is_directory = False
                
                handler.on_created(event)
        
        # Verify all code files were processed
        assert mock_process.call_count == len(code_files)
        
        # Verify Gemini CLI was used
        for call in mock_process.call_args_list:
            assert call[0][0] == AgentType.GEMINI_CLI