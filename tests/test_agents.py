"""Tests for agent processing functionality."""

import pytest
import asyncio
from pathlib import Path
from unittest.mock import Mock, AsyncMock, patch, MagicMock
import subprocess

# Import the classes we're testing
import sys
sys.path.append(str(Path(__file__).parent.parent))

from sfs_agentic_drop_zone import (
    Agents, PromptArgs, AgentType, FILE_PATH_PLACEHOLDER
)


class TestPromptArgs:
    """Tests for PromptArgs model."""
    
    def test_prompt_args_minimal(self):
        """Test PromptArgs with minimal required fields."""
        args = PromptArgs(
            reusable_prompt=".claude/commands/echo.md",
            file_path="/path/to/file.txt"
        )
        
        assert args.reusable_prompt == ".claude/commands/echo.md"
        assert args.file_path == "/path/to/file.txt"
        assert args.model is None  # default
        assert args.mcp_server_file is None  # default
        assert args.zone_name is None  # default
        assert args.zone_color == "cyan"  # default

    def test_prompt_args_full(self):
        """Test PromptArgs with all fields."""
        args = PromptArgs(
            reusable_prompt=".claude/commands/analyze.md",
            file_path="/path/to/document.md",
            model="sonnet",
            mcp_server_file="mcp.yaml",
            zone_name="test_zone",
            zone_color="blue"
        )
        
        assert args.reusable_prompt == ".claude/commands/analyze.md"
        assert args.file_path == "/path/to/document.md"
        assert args.model == "sonnet"
        assert args.mcp_server_file == "mcp.yaml"
        assert args.zone_name == "test_zone"
        assert args.zone_color == "blue"


class TestAgentsBuildPrompt:
    """Tests for Agents.build_prompt() method."""
    
    def test_build_prompt_file_exists_no_placeholder(self, prompt_file_simple):
        """Test building prompt from file without placeholder."""
        # Create a simple prompt without placeholder
        prompt_content = "Analyze this file and provide feedback."
        prompt_file_simple.write_text(prompt_content)
        
        result = Agents.build_prompt(str(prompt_file_simple), "/path/to/test.txt")
        
        assert result == prompt_content

    def test_build_prompt_file_exists_with_placeholder(self, temp_dir):
        """Test building prompt from file with FILE_PATH placeholder."""
        prompt_file = temp_dir / "prompt_with_placeholder.md"
        prompt_content = f"Process the file at {FILE_PATH_PLACEHOLDER} and summarize it."
        prompt_file.write_text(prompt_content)
        
        file_path = "/path/to/document.txt"
        result = Agents.build_prompt(str(prompt_file), file_path)
        
        expected = f"Process the file at {file_path} and summarize it."
        assert result == expected

    def test_build_prompt_multiple_placeholders(self, temp_dir):
        """Test building prompt with multiple FILE_PATH placeholders."""
        prompt_file = temp_dir / "multi_placeholder.md"
        prompt_content = f"""
# File Analysis

File location: {FILE_PATH_PLACEHOLDER}
Please analyze {FILE_PATH_PLACEHOLDER} and provide insights.

Input: {FILE_PATH_PLACEHOLDER}
"""
        prompt_file.write_text(prompt_content)
        
        file_path = "/data/analysis.txt"
        result = Agents.build_prompt(str(prompt_file), file_path)
        
        # All placeholders should be replaced
        assert FILE_PATH_PLACEHOLDER not in result
        assert result.count(file_path) == 3

    def test_build_prompt_file_not_found(self, temp_dir):
        """Test build_prompt with non-existent prompt file."""
        non_existent_file = str(temp_dir / "missing.md")
        
        with pytest.raises(FileNotFoundError) as exc_info:
            Agents.build_prompt(non_existent_file, "/path/to/file.txt")
        
        assert "Reusable prompt file not found" in str(exc_info.value)
        assert non_existent_file in str(exc_info.value)

    def test_build_prompt_path_is_directory(self, temp_dir):
        """Test build_prompt when prompt path is a directory."""
        directory_path = temp_dir / "not_a_file"
        directory_path.mkdir()
        
        with pytest.raises(ValueError) as exc_info:
            Agents.build_prompt(str(directory_path), "/path/to/file.txt")
        
        assert "Reusable prompt path is not a file" in str(exc_info.value)

    @patch('pathlib.Path.read_text')
    def test_build_prompt_file_read_error(self, mock_read_text, prompt_file_simple):
        """Test build_prompt when file cannot be read."""
        mock_read_text.side_effect = PermissionError("Permission denied")
        
        with pytest.raises(Exception) as exc_info:
            Agents.build_prompt(str(prompt_file_simple), "/path/to/file.txt")
        
        assert "Failed to read prompt file" in str(exc_info.value)


class TestAgentsClaudeCode:
    """Tests for Agents.prompt_claude_code() method."""
    
    @patch('sfs_agentic_drop_zone.console')
    @patch('subprocess.run')
    @patch.dict('os.environ', {'CLAUDE_CODE_PATH': '/usr/local/bin/claude'})
    @pytest.mark.asyncio
    async def test_prompt_claude_code_success(self, mock_subprocess, mock_console, prompt_file_simple):
        """Test successful Claude Code processing."""
        # Setup mock process result
        mock_result = Mock()
        mock_result.stdout = "Claude response output"
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        # Create test args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt",
            model="sonnet"
        )
        
        # Execute
        await Agents.prompt_claude_code(args)
        
        # Verify subprocess was called with correct arguments
        mock_subprocess.assert_called_once()
        call_args = mock_subprocess.call_args[0][0]  # Get the command list
        assert '/bin/bash' == call_args[0]
        assert '-c' == call_args[1]
        # Check the actual command contains the expected flags
        assert '/usr/local/bin/claude' in call_args[2]
        assert '--print' in call_args[2]
        assert '--dangerously-skip-permissions' in call_args[2]

    @patch('sfs_agentic_drop_zone.console')
    @patch('subprocess.run')
    @pytest.mark.asyncio
    async def test_prompt_claude_code_no_model(self, mock_subprocess, mock_console, prompt_file_simple):
        """Test Claude Code processing without explicit model."""
        # Setup mock process result
        mock_result = Mock()
        mock_result.stdout = "Claude response"
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        # Create test args without model
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Execute
        await Agents.prompt_claude_code(args)
        
        # Verify subprocess was called
        mock_subprocess.assert_called_once()

    @patch('sfs_agentic_drop_zone.console')
    @patch('subprocess.run')
    @pytest.mark.asyncio
    async def test_prompt_claude_code_with_mcp(self, mock_subprocess, mock_console, prompt_file_simple):
        """Test Claude Code processing with MCP server file."""
        # Setup mock process result
        mock_result = Mock()
        mock_result.stdout = "Claude response with MCP"
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        # Create test args with MCP
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt",
            mcp_server_file="mcp_config.yaml"
        )
        
        # Execute
        await Agents.prompt_claude_code(args)
        
        # Verify subprocess was called
        mock_subprocess.assert_called_once()


class TestAgentsGeminiCLI:
    """Tests for Agents.prompt_gemini_cli() method."""
    
    @patch('sfs_agentic_drop_zone.console')
    @patch('asyncio.create_subprocess_exec')
    @pytest.mark.asyncio
    async def test_prompt_gemini_cli_success(self, mock_subprocess, mock_console, prompt_file_simple):
        """Test successful Gemini CLI processing."""
        # Setup mock process
        mock_process = AsyncMock()
        mock_process.stdout = AsyncMock()
        mock_process.stdout.readline = AsyncMock(side_effect=[b"Gemini response output\n", b""])
        mock_process.stderr = AsyncMock()
        mock_process.stderr.readline = AsyncMock(return_value=b"")
        mock_process.wait = AsyncMock(return_value=0)
        mock_subprocess.return_value = mock_process
        
        # Create test args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Execute
        await Agents.prompt_gemini_cli(args)
        
        # Verify subprocess was called
        mock_subprocess.assert_called_once()
        call_args = mock_subprocess.call_args
        assert "gemini" in call_args[0][0]  # Command should contain 'gemini'

    @patch('sfs_agentic_drop_zone.console')
    @patch('asyncio.create_subprocess_exec')
    @pytest.mark.asyncio
    async def test_prompt_gemini_cli_no_output(self, mock_subprocess, mock_console, prompt_file_simple):
        """Test Gemini CLI processing with no output."""
        # Setup mock process with empty output
        mock_process = AsyncMock()
        mock_process.stdout = AsyncMock()
        mock_process.stdout.readline = AsyncMock(return_value=b"")
        mock_process.stderr = AsyncMock()
        mock_process.stderr.readline = AsyncMock(return_value=b"")
        mock_process.wait = AsyncMock(return_value=0)
        mock_subprocess.return_value = mock_process
        
        # Create test args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Execute
        await Agents.prompt_gemini_cli(args)
        
        # Should handle empty output gracefully
        mock_subprocess.assert_called_once()

    @patch('sfs_agentic_drop_zone.console')
    @patch('asyncio.create_subprocess_exec')
    @pytest.mark.asyncio
    async def test_prompt_gemini_cli_not_found(self, mock_subprocess, mock_console, prompt_file_simple):
        """Test Gemini CLI processing when CLI not found."""
        # Setup subprocess to raise FileNotFoundError
        mock_subprocess.side_effect = FileNotFoundError("Command not found")
        
        # Create test args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Execute - should not raise, but handle gracefully
        await Agents.prompt_gemini_cli(args)
        
        # Verify error was handled
        mock_console.print.assert_called()

    @patch('sfs_agentic_drop_zone.console')
    @patch('asyncio.create_subprocess_exec')
    @pytest.mark.asyncio
    async def test_prompt_gemini_cli_error(self, mock_subprocess, mock_console, prompt_file_simple):
        """Test Gemini CLI processing with subprocess error."""
        # Setup subprocess to raise generic exception
        mock_subprocess.side_effect = Exception("Subprocess failed")
        
        # Create test args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Execute - should handle error gracefully
        await Agents.prompt_gemini_cli(args)
        
        # Verify error was handled
        mock_console.print.assert_called()


class TestAgentsCodexCLI:
    """Tests for Agents.prompt_codex_cli() method."""
    
    @pytest.mark.asyncio
    async def test_prompt_codex_cli_not_implemented(self, prompt_file_simple):
        """Test that Codex CLI raises NotImplementedError."""
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        with pytest.raises(NotImplementedError) as exc_info:
            await Agents.prompt_codex_cli(args)
        
        assert "Codex CLI agent not yet implemented" in str(exc_info.value)


class TestAgentsProcessWithAgent:
    """Tests for Agents.process_with_agent() method."""
    
    @patch('sfs_agentic_drop_zone.Agents.prompt_claude_code')
    @pytest.mark.asyncio
    async def test_process_with_claude_code(self, mock_claude, prompt_file_simple):
        """Test routing to Claude Code agent."""
        mock_claude.return_value = None
        
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        await Agents.process_with_agent(AgentType.CLAUDE_CODE, args)
        
        mock_claude.assert_called_once_with(args)

    @patch('sfs_agentic_drop_zone.Agents.prompt_gemini_cli')
    @pytest.mark.asyncio
    async def test_process_with_gemini_cli(self, mock_gemini, prompt_file_simple):
        """Test routing to Gemini CLI agent."""
        mock_gemini.return_value = None
        
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        await Agents.process_with_agent(AgentType.GEMINI_CLI, args)
        
        mock_gemini.assert_called_once_with(args)

    @patch('sfs_agentic_drop_zone.console')
    @patch('sfs_agentic_drop_zone.Agents.prompt_codex_cli')
    @pytest.mark.asyncio
    async def test_process_with_codex_cli(self, mock_codex, mock_console, prompt_file_simple):
        """Test routing to Codex CLI agent."""
        mock_codex.side_effect = NotImplementedError("Codex CLI agent not yet implemented")
        
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Should handle NotImplementedError gracefully
        await Agents.process_with_agent(AgentType.CODEX_CLI, args)
        
        mock_codex.assert_called_once_with(args)
        # Verify error was logged
        mock_console.print.assert_called()

    @patch('sfs_agentic_drop_zone.console')
    @pytest.mark.asyncio
    async def test_process_with_unknown_agent(self, mock_console, prompt_file_simple):
        """Test routing with unknown agent type."""
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Use invalid agent type
        invalid_agent = "invalid_agent"
        
        # Should handle gracefully and log error
        await Agents.process_with_agent(invalid_agent, args)
        
        # Verify error was logged
        mock_console.print.assert_called()

    @patch('sfs_agentic_drop_zone.Agents.prompt_claude_code')
    @patch('sfs_agentic_drop_zone.console')
    @pytest.mark.asyncio
    async def test_process_with_agent_exception(self, mock_console, mock_claude, prompt_file_simple):
        """Test exception handling in process_with_agent."""
        # Make agent method raise exception
        mock_claude.side_effect = Exception("Agent processing failed")
        
        args = PromptArgs(
            reusable_prompt=str(prompt_file_simple),
            file_path="/path/to/test.txt"
        )
        
        # Should handle exception gracefully
        await Agents.process_with_agent(AgentType.CLAUDE_CODE, args)
        
        # Verify error was logged
        mock_console.print.assert_called()


@pytest.mark.unit
class TestAgentsIntegration:
    """Integration tests for agent functionality."""
    
    @patch('sfs_agentic_drop_zone.console')
    @patch('subprocess.run')
    @pytest.mark.asyncio
    async def test_full_claude_workflow(self, mock_subprocess, mock_console, prompt_file_complex, test_file_txt):
        """Test complete workflow with Claude Code agent."""
        # Setup mock process result
        mock_result = Mock()
        mock_result.stdout = "Analysis complete"
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        # Create realistic args
        args = PromptArgs(
            reusable_prompt=str(prompt_file_complex),
            file_path=str(test_file_txt),
            model="sonnet",
            zone_name="analysis_zone",
            zone_color="blue"
        )
        
        # Execute full workflow
        await Agents.process_with_agent(AgentType.CLAUDE_CODE, args)
        
        # Verify the subprocess was called
        mock_subprocess.assert_called_once()
        
        # Verify console output was called
        assert mock_console.print.call_count > 0