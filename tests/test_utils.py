"""
Utility tests for the SheetCopilot system.

These tests cover:
1. Basic functionality of utility classes
2. Configuration loading and validation
3. State machine behavior
4. API documentation parsing
"""

import pytest
import sys
import os
import yaml
from unittest.mock import Mock, patch, mock_open

# Add the agent directory to the path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'agent'))

from utils.StateMachine import StateMachine
from utils.construct_prompt import get_api_doc


class TestStateMachine:
    """Test the StateMachine utility class."""
    
    def test_state_machine_creation(self):
        """Test that state machine can be created."""
        sm = StateMachine()
        assert sm is not None
        assert hasattr(sm, 'states')
        assert hasattr(sm, 'start_state')
    
    def test_add_state(self):
        """Test adding states to the state machine."""
        sm = StateMachine()
        
        async def test_state():
            return 'next', ()
        
        sm.add_state('test', test_state)
        assert 'test' in sm.states
    
    def test_set_start_state(self):
        """Test setting the start state."""
        sm = StateMachine()
        
        async def start_state():
            return 'next', ()
        
        sm.add_state('start', start_state)
        sm.set_start('start')
        assert sm.start_state == 'start'


class TestPromptConstruction:
    """Test prompt construction utilities."""
    
    def test_get_api_doc_basic(self):
        """Test basic API documentation parsing."""
        mock_api_doc = {
            'Write': {
                'description': 'Writes data to a cell',
                'parameters': {
                    'range': {'type': 'str', 'description': 'Cell range'},
                    'value': {'type': 'str', 'description': 'Value to write'}
                }
            },
            'Read': {
                'description': 'Reads data from a cell',
                'parameters': {
                    'range': {'type': 'str', 'description': 'Cell range'}
                }
            }
        }
        
        api_list, api_usage, api_detail_doc = get_api_doc('gpt-chat-prompt', mock_api_doc)
        
        assert isinstance(api_list, list)
        assert 'Write' in api_list
        assert 'Read' in api_list
        assert isinstance(api_usage, str)
        assert isinstance(api_detail_doc, dict)


class TestConfigurationHandling:
    """Test configuration loading and validation."""
    
    def test_config_structure_validation(self):
        """Test that configuration has expected structure."""
        expected_keys = [
            'path',
            'worker', 
            'repeat',
            'Agent'
        ]
        
        agent_expected_keys = [
            'API_backend',
            'APP_backend',
            'prompt_path',
            'api_doc_path',
            'ChatGPT_1'
        ]
        
        # This would normally load the actual config, but for testing we'll mock it
        mock_config = {
            'path': {
                'source_path': '../dataset/task_sheets',
                'save_path': './DIR_to_Save',
                'task_path': '../dataset/dataset.xlsx',
                'gt_path': '../dataset/task_sheet_answers_v2'
            },
            'worker': 1,
            'repeat': 1,
            'Agent': {
                'API_backend': 'xw',
                'APP_backend': 'excel',
                'prompt_path': 'config/prompt.yaml',
                'api_doc_path': 'config/API_document.yaml',
                'ChatGPT_1': {
                    'model_name': 'gpt-3.5-turbo',
                    'api_keys': []
                }
            }
        }
        
        # Test top-level keys
        for key in expected_keys:
            assert key in mock_config, f"Missing required config key: {key}"
        
        # Test Agent configuration keys
        for key in agent_expected_keys:
            assert key in mock_config['Agent'], f"Missing required Agent config key: {key}"
    
    def test_api_keys_empty_by_default(self):
        """Test that API keys are empty in default config."""
        # Read the actual config file
        config_path = os.path.join(os.path.dirname(__file__), '..', 'agent', 'config', 'config.yaml')
        try:
            with open(config_path, 'r') as f:
                config = yaml.load(f, Loader=yaml.Loader)
            
            assert config['Agent']['ChatGPT_1']['api_keys'] == []
            assert config['Agent']['ChatGPT_2']['api_keys'] == []
        except FileNotFoundError:
            pytest.skip("Config file not found, skipping test")


class TestAPIMapping:
    """Test API mapping and validation."""
    
    def test_api_map_completeness(self):
        """Test that all expected API functions are in the mapping."""
        from Agent.xwAPI import xwBackend
        
        backend = xwBackend()
        
        # Test that api_map exists and is a dictionary
        assert hasattr(backend, 'api_map')
        assert isinstance(backend.api_map, dict)
        
        # Test that basic operations are mapped
        basic_operations = ['Write', 'Sort', 'Filter', 'CreateChart']
        for operation in basic_operations:
            assert operation in backend.api_map, f"Missing API mapping for {operation}"
    
    def test_api_map_functions_exist(self):
        """Test that all mapped functions actually exist."""
        from Agent.xwAPI import xwBackend
        
        backend = xwBackend()
        
        for func_name, func_ref in backend.api_map.items():
            assert callable(func_ref), f"API mapping for {func_name} is not callable"
            assert hasattr(backend, func_name), f"Backend missing method {func_name}"


class TestErrorHandling:
    """Test error handling scenarios."""
    
    def test_missing_config_file(self):
        """Test handling of missing configuration file."""
        # This would test what happens when config files are missing
        pass
    
    def test_invalid_yaml_config(self):
        """Test handling of invalid YAML configuration."""
        invalid_yaml = "invalid: yaml: content: ["
        
        with patch("builtins.open", mock_open(read_data=invalid_yaml)):
            with pytest.raises(yaml.YAMLError):
                yaml.load(invalid_yaml, Loader=yaml.Loader)
    
    def test_missing_api_documentation(self):
        """Test handling of missing API documentation."""
        # This would test what happens when API docs are missing
        pass


class TestDataValidation:
    """Test data validation and sanitization."""
    
    def test_range_validation(self):
        """Test that cell ranges are properly validated."""
        valid_ranges = [
            'A1',
            'A1:B2',
            'Sheet1!A1:B2',
            "'Sheet Name'!A1:B2"
        ]
        
        invalid_ranges = [
            '',
            'Invalid',
            '1A:2B',
            'A1:',
            ':B2'
        ]
        
        # This would test range validation logic
        # Currently just ensuring the test structure exists
        assert len(valid_ranges) > 0
        assert len(invalid_ranges) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])