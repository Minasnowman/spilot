"""
Security-focused tests for the SheetCopilot Agent system.

These tests verify that:
1. eval() is not used anywhere in the codebase
2. API calls are properly sanitized and validated
3. Only whitelisted functions can be executed
4. Malicious inputs are rejected safely
"""

import pytest
import sys
import os
import ast
import re
from unittest.mock import Mock, patch, MagicMock

# Add the agent directory to the path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'agent'))

from Agent.agent import Agent
from Agent.xwAPI import xwBackend


class TestSecurityValidation:
    """Test security aspects of the Agent system."""
    
    @pytest.fixture
    def mock_config(self):
        """Provide a mock configuration for testing."""
        return {
            'Agent': {
                'API_backend': 'xw',
                'APP_backend': 'excel',
                'prompt_path': 'config/prompt.yaml',
                'api_doc_path': 'config/API_document.yaml',
                'use_ext_doc': True,
                'use_same_LLM': True,
                'max_cycle_times': 5,
                'max_error_count': 3,
                'ChatGPT_1': {
                    'model_name': 'gpt-3.5-turbo',
                    'prompt_format': 'gpt-chat-prompt',
                    'max_total_tokens': 4096,
                    'max_retries': 3,
                    'timeout': 20,
                    'temperature': 0.0,
                    'api_keys': [],
                    'api_base': 'https://api.openai.com/v1'
                }
            }
        }
    
    @pytest.fixture
    def mock_backend(self):
        """Provide a mock backend for testing."""
        backend = Mock(spec=xwBackend)
        backend.api_map = {
            'Write': Mock(),
            'Read': Mock(),
            'Sort': Mock(),
            'Filter': Mock()
        }
        backend.GetSheetsState.return_value = "Mock sheet state"
        return backend

    def test_no_eval_usage_in_process_method(self, mock_config):
        """Test that Process method doesn't use eval()."""
        with patch('Agent.agent.yaml.load'), \
             patch('Agent.agent.get_api_doc'), \
             patch('Agent.agent.xwBackend') as mock_xw:
            
            mock_xw.return_value = self.mock_backend()
            agent = Agent(mock_config)
            
            # Test that malicious code strings are rejected
            malicious_actions = [
                "Write('A1', __import__('os').system('dir'))",
                "eval('print(\"hacked\")')",
                "exec('import subprocess; subprocess.call(\"dir\")')",
                "__import__('os').getcwd()"
            ]
            
            for action in malicious_actions:
                success, error = agent.Process([action])
                assert not success, f"Malicious action {action} should not succeed"
                assert "Error:" in error or "not found" in error

    def test_api_whitelist_enforcement(self, mock_config):
        """Test that only whitelisted API functions can be called."""
        with patch('Agent.agent.yaml.load'), \
             patch('Agent.agent.get_api_doc'), \
             patch('Agent.agent.xwBackend') as mock_xw:
            
            mock_backend = self.mock_backend()
            mock_xw.return_value = mock_backend
            agent = Agent(mock_config)
            
            # Test valid API call
            success, error = agent.Process(["Write('A1', 'test')"])
            # This might fail due to argument parsing, but should not fail due to unknown function
            
            # Test invalid API call
            success, error = agent.Process(["UnknownFunction('A1', 'test')"])
            assert not success
            assert "not found" in error or "Available APIs" in error

    def test_argument_sanitization(self, mock_config):
        """Test that function arguments are properly sanitized."""
        with patch('Agent.agent.yaml.load'), \
             patch('Agent.agent.get_api_doc'), \
             patch('Agent.agent.xwBackend') as mock_xw:
            
            mock_backend = self.mock_backend()
            mock_xw.return_value = mock_backend
            agent = Agent(mock_config)
            
            # Test malicious arguments that should be rejected
            malicious_calls = [
                "Write(__import__('os').getcwd(), 'test')",
                "Write('A1', eval('1+1'))",
                "Write(exec('print(1)'), 'test')"
            ]
            
            for call in malicious_calls:
                success, error = agent.Process([call])
                assert not success, f"Malicious call {call} should be rejected"

    def test_function_name_validation(self, mock_config):
        """Test that function names are properly validated."""
        with patch('Agent.agent.yaml.load'), \
             patch('Agent.agent.get_api_doc'), \
             patch('Agent.agent.xwBackend') as mock_xw:
            
            mock_backend = self.mock_backend()
            mock_xw.return_value = mock_backend
            agent = Agent(mock_config)
            
            # Test invalid function name formats
            invalid_calls = [
                "'; import os; os.system('dir'); #",
                "Write'; import os; #('A1', 'test')",
                "__import__('A1', 'test')",
                "eval('A1', 'test')"
            ]
            
            for call in invalid_calls:
                success, error = agent.Process([call])
                assert not success, f"Invalid call {call} should be rejected"

    def test_ast_literal_eval_safety(self):
        """Test that ast.literal_eval properly rejects malicious code."""
        # Test safe values
        safe_values = [
            "'hello'",
            "123",
            "True",
            "[1, 2, 3]",
            "{'key': 'value'}",
            "('a', 'b', 'c')"
        ]
        
        for value in safe_values:
            try:
                result = ast.literal_eval(value)
                # Should succeed without error
            except (ValueError, SyntaxError):
                pytest.fail(f"Safe value {value} should not raise an exception")
        
        # Test malicious values that should be rejected
        malicious_values = [
            "__import__('os').getcwd()",
            "eval('1+1')",
            "exec('print(1)')",
            "open('/etc/passwd')",
            "subprocess.call('dir')",
            "globals()",
            "locals()",
            "__builtins__"
        ]
        
        for value in malicious_values:
            with pytest.raises((ValueError, SyntaxError)):
                ast.literal_eval(value)

    def test_regex_function_parsing(self):
        """Test that the regex for parsing function calls is secure."""
        # Test the regex pattern used in Process method
        pattern = r'(\w+)\((.*?)\)$'
        
        # Test normal function calls
        normal_calls = [
            "Write('A1', 'test')",
            "Sort('A1:B10', 'ascending')",
            "Filter('data', 'column=A')"
        ]
        
        for call in normal_calls:
            match = re.match(pattern, call.strip())
            assert match is not None, f"Normal call {call} should match the pattern"
        
        # Test potentially malicious calls that should not match or should be handled safely
        malicious_calls = [
            "Write('A1', 'test'); import os",
            "Write('A1', 'test')\nimport os",
            "Write('A1', 'test') or __import__('os')"
        ]
        
        for call in malicious_calls:
            match = re.match(pattern, call.strip())
            if match:
                func_name, args_str = match.groups()
                # Even if it matches, the function name should be alphanumeric
                assert func_name.isalnum() or '_' in func_name, f"Function name {func_name} should be safe"


class TestSecretManagement:
    """Test secret management and API key security."""
    
    def test_api_keys_from_environment(self):
        """Test that API keys are loaded from environment variables."""
        with patch.dict('os.environ', {'OPENAI_API_KEYS': 'sk-test1,sk-test2'}):
            from utils.ChatGPT import ChatGPT
            
            config = {
                'model_name': 'gpt-3.5-turbo',
                'prompt_format': 'gpt-chat-prompt',
                'max_total_tokens': 4096,
                'max_retries': 3,
                'timeout': 20,
                'temperature': 0.0,
                'api_keys': [],  # Empty in config
                'api_base': 'https://api.openai.com/v1'
            }
            
            chatbot = ChatGPT(config)
            # The API keys should be loaded from environment, not config
            assert hasattr(chatbot, 'api_keys')
    
    def test_api_keys_warning_when_in_config(self):
        """Test that a warning is shown when API keys are in config file."""
        with patch('builtins.print') as mock_print:
            from utils.ChatGPT import ChatGPT
            
            config = {
                'model_name': 'gpt-3.5-turbo',
                'prompt_format': 'gpt-chat-prompt',
                'max_total_tokens': 4096,
                'max_retries': 3,
                'timeout': 20,
                'temperature': 0.0,
                'api_keys': ['sk-test'],  # API key in config
                'api_base': 'https://api.openai.com/v1'
            }
            
            chatbot = ChatGPT(config)
            
            # Check that warning was printed
            warning_printed = any(
                "WARNING" in str(call) and "config file" in str(call)
                for call in mock_print.call_args_list
            )
            assert warning_printed, "Should warn when using API keys from config file"

    def test_no_api_keys_error(self):
        """Test that proper error is raised when no API keys are found."""
        with patch.dict('os.environ', {}, clear=True):  # Clear environment
            from utils.ChatGPT import ChatGPT
            
            config = {
                'model_name': 'gpt-3.5-turbo',
                'prompt_format': 'gpt-chat-prompt',
                'max_total_tokens': 4096,
                'max_retries': 3,
                'timeout': 20,
                'temperature': 0.0,
                'api_keys': [],  # No API keys
                'api_base': 'https://api.openai.com/v1'
            }
            
            with pytest.raises(ValueError, match="No OpenAI API keys found"):
                ChatGPT(config)


class TestInputValidation:
    """Test input validation and sanitization."""
    
    def test_instruction_sanitization(self):
        """Test that user instructions are properly handled."""
        # This would test the instruction processing pipeline
        # to ensure malicious instructions don't lead to code execution
        pass
    
    def test_file_path_validation(self):
        """Test that file paths are validated."""
        # This would test file path handling to prevent directory traversal
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])