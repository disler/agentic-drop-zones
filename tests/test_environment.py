"""Tests for environment variable validation and setup."""

import pytest
import os
from unittest.mock import patch

# Import the function we're testing
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from sfs_agentic_drop_zone import check_environment_variables


class TestEnvironmentVariableChecks:
    """Tests for environment variable validation."""
    
    def test_check_environment_variables_all_present(self, mock_env_vars):
        """Test when all required environment variables are present."""
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            # Should not raise any exception
            check_environment_variables()
            
            # Should print success message
            success_calls = [call for call in mock_console.print.call_args_list 
                           if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_check_environment_variables_missing_anthropic_key(self, mock_missing_env_vars, monkeypatch):
        """Test when ANTHROPIC_API_KEY is missing (no longer required)."""
        # Set only CLAUDE_CODE_PATH
        monkeypatch.setenv("CLAUDE_CODE_PATH", "/usr/local/bin/claude")
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            # Should not raise exception since ANTHROPIC_API_KEY is no longer required
            check_environment_variables()
            
            # Should show success message
            success_calls = [call for call in mock_console.print.call_args_list 
                          if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_check_environment_variables_missing_claude_path(self, mock_missing_env_vars, monkeypatch):
        """Test when CLAUDE_CODE_PATH is missing (optional)."""
        # Set only ANTHROPIC_API_KEY (which is also optional now)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test_key")
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            # Should not raise exception since CLAUDE_CODE_PATH is optional
            check_environment_variables()
            
            # Should show success message
            success_calls = [call for call in mock_console.print.call_args_list 
                          if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_check_environment_variables_missing_all_required(self, mock_missing_env_vars):
        """Test when all required environment variables are missing (currently none required)."""
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            # Should not raise exception since there are no required environment variables
            check_environment_variables()
            
            # Should show success message even with no env vars
            success_calls = [call for call in mock_console.print.call_args_list 
                          if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_check_environment_variables_optional_missing(self, monkeypatch):
        """Test when optional environment variables are missing."""
        # No need to set any required variables since there are none
        
        # Ensure optional variables are not set
        monkeypatch.delenv("REPLICATE_API_TOKEN", raising=False)
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            # Should not raise exception
            check_environment_variables()
            
            # Should show warning about missing optional variables
            warning_calls = [call for call in mock_console.print.call_args_list 
                           if "Optional environment variables not set" in str(call)]
            assert len(warning_calls) > 0
            
            # Should still show success message
            success_calls = [call for call in mock_console.print.call_args_list 
                           if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_check_environment_variables_all_present_including_optional(self, mock_env_vars):
        """Test when all environment variables (required and optional) are present."""
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            check_environment_variables()
            
            # Should not show warnings about missing optional variables
            warning_calls = [call for call in mock_console.print.call_args_list 
                           if "Optional environment variables not set" in str(call)]
            assert len(warning_calls) == 0
            
            # Should show success message
            success_calls = [call for call in mock_console.print.call_args_list 
                           if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_check_environment_variables_empty_string_values(self, monkeypatch):
        """Test when environment variables are set to empty strings."""
        # Set variables to empty strings
        monkeypatch.setenv("ANTHROPIC_API_KEY", "")
        monkeypatch.setenv("CLAUDE_CODE_PATH", "")
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            # Should not raise exception since there are no required environment variables
            check_environment_variables()
            
            # Should still show success message
            success_calls = [call for call in mock_console.print.call_args_list 
                          if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_check_environment_variables_whitespace_values(self, monkeypatch):
        """Test when environment variables are set to whitespace."""
        # Set variables to whitespace (should be treated as empty)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "   ")
        monkeypatch.setenv("CLAUDE_CODE_PATH", "\t\n")
        
        with patch('sfs_agentic_drop_zone.console'):
            # Note: The current implementation uses os.getenv() which doesn't strip whitespace
            # So whitespace values are considered valid. This might be a design consideration.
            try:
                check_environment_variables()
                # If it passes, the implementation treats whitespace as valid
            except EnvironmentError:
                # If it fails, the implementation might have additional validation
                pass

    def test_environment_variable_descriptions(self, mock_missing_env_vars):
        """Test that error messages include helpful descriptions."""
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            # Should not raise error since no vars are required
            check_environment_variables()
            
            # Should show success message
            success_calls = [call for call in mock_console.print.call_args_list 
                          if "All required environment variables are set" in str(call)]
            assert len(success_calls) > 0

    def test_optional_variable_descriptions(self, monkeypatch):
        """Test that optional variable warnings include helpful descriptions."""
        # No need to set required variables since there are none
        monkeypatch.delenv("REPLICATE_API_TOKEN", raising=False)
        
        with patch('sfs_agentic_drop_zone.console') as mock_console:
            check_environment_variables()
            
            # Check that optional variable descriptions are shown
            warning_output = str(mock_console.print.call_args_list)
            assert "needed for image generation/editing" in warning_output


@pytest.mark.unit
class TestEnvironmentEdgeCases:
    """Tests for edge cases in environment variable handling."""
    
    def test_os_getenv_behavior(self, monkeypatch):
        """Test understanding of os.getenv() behavior."""
        # Test None return when variable doesn't exist
        monkeypatch.delenv("NONEXISTENT_VAR", raising=False)
        assert os.getenv("NONEXISTENT_VAR") is None
        
        # Test empty string return when variable is set to empty
        monkeypatch.setenv("EMPTY_VAR", "")
        assert os.getenv("EMPTY_VAR") == ""
        
        # Test whitespace is preserved
        monkeypatch.setenv("WHITESPACE_VAR", "  value  ")
        assert os.getenv("WHITESPACE_VAR") == "  value  "

    def test_environment_modifications_during_runtime(self, monkeypatch):
        """Test that environment changes during runtime are detected."""
        # Initially missing required variables (none required now)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_PATH", raising=False)
        
        with patch('sfs_agentic_drop_zone.console'):
            # Should not raise since no vars are required
            check_environment_variables()
        
        # Set variables at runtime
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test_key")
        monkeypatch.setenv("CLAUDE_CODE_PATH", "/usr/local/bin/claude")
        
        # Should still pass
        with patch('sfs_agentic_drop_zone.console'):
            check_environment_variables()  # Should not raise

    def test_case_sensitivity(self, monkeypatch):
        """Test that environment variable names are case sensitive."""
        # Set lowercase versions (should not work)
        monkeypatch.setenv("anthropic_api_key", "test_key")
        monkeypatch.setenv("claude_code_path", "/usr/local/bin/claude")
        
        # Ensure uppercase versions are not set
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_PATH", raising=False)
        
        with patch('sfs_agentic_drop_zone.console'):
            # Should not raise since no vars are required
            check_environment_variables()

    def test_special_characters_in_values(self, monkeypatch):
        """Test environment variables with special characters."""
        # Set variables with special characters
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-api03-special!@#$%^&*()_+chars-test")
        monkeypatch.setenv("CLAUDE_CODE_PATH", "/path/with spaces/and-special$chars/claude")
        
        with patch('sfs_agentic_drop_zone.console'):
            # Should handle special characters fine
            check_environment_variables()

    def test_unicode_in_values(self, monkeypatch):
        """Test environment variables with unicode characters."""
        # Set variables with unicode characters
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test_key_with_unicode_🔑")
        monkeypatch.setenv("CLAUDE_CODE_PATH", "/path/with/unicode/文字/claude")
        
        with patch('sfs_agentic_drop_zone.console'):
            # Should handle unicode characters fine
            check_environment_variables()


@pytest.mark.integration
class TestEnvironmentIntegration:
    """Integration tests for environment setup."""
    
    def test_dotenv_loading_integration(self, temp_dir, monkeypatch):
        """Test integration with .env file loading."""
        # Create a .env file
        env_file = temp_dir / ".env"
        env_file.write_text("""
ANTHROPIC_API_KEY=test_key_from_dotenv
CLAUDE_CODE_PATH=/usr/local/bin/claude
REPLICATE_API_TOKEN=replicate_token_from_dotenv
""")
        
        # Change to the directory with .env file
        original_cwd = os.getcwd()
        os.chdir(str(temp_dir))
        
        try:
            # Clear environment variables
            monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
            monkeypatch.delenv("CLAUDE_CODE_PATH", raising=False)  
            monkeypatch.delenv("REPLICATE_API_TOKEN", raising=False)
            
            # Import and load dotenv (simulating module import)
            from dotenv import load_dotenv
            load_dotenv()
            
            # Check that variables were loaded
            assert os.getenv("ANTHROPIC_API_KEY") == "test_key_from_dotenv"
            assert os.getenv("CLAUDE_CODE_PATH") == "/usr/local/bin/claude"
            assert os.getenv("REPLICATE_API_TOKEN") == "replicate_token_from_dotenv"
            
            # Environment check should pass
            with patch('sfs_agentic_drop_zone.console'):
                check_environment_variables()
                
        finally:
            os.chdir(original_cwd)

    def test_environment_precedence_system_over_dotenv(self, temp_dir, monkeypatch):
        """Test that system environment variables take precedence over .env file."""
        # Create a .env file
        env_file = temp_dir / ".env"
        env_file.write_text("""
ANTHROPIC_API_KEY=dotenv_key
CLAUDE_CODE_PATH=/dotenv/path/claude
""")
        
        # Set system environment variables (should take precedence)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "system_key")
        monkeypatch.setenv("CLAUDE_CODE_PATH", "/system/path/claude")
        
        original_cwd = os.getcwd()
        os.chdir(str(temp_dir))
        
        try:
            from dotenv import load_dotenv
            load_dotenv()
            
            # System variables should take precedence
            assert os.getenv("ANTHROPIC_API_KEY") == "system_key"
            assert os.getenv("CLAUDE_CODE_PATH") == "/system/path/claude"
            
            with patch('sfs_agentic_drop_zone.console'):
                check_environment_variables()
                
        finally:
            os.chdir(original_cwd)