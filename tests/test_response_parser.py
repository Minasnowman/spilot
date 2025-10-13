"""
Comprehensive tests for Response Parser
Target: 95%+ coverage for response_parser.py
"""

import pytest
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.llm.response_parser import ResponseParser


class TestResponseParserInitialization:
    """Test parser initialization"""
    
    def test_init(self):
        """Test parser initialization"""
        parser = ResponseParser()
        
        assert parser is not None
        assert hasattr(parser, 'valid_operations')
        assert isinstance(parser.valid_operations, set)
        assert len(parser.valid_operations) > 0
    
    def test_valid_operations_loaded(self):
        """Test valid operations are loaded"""
        parser = ResponseParser()
        
        # Check some expected operations
        assert 'Write' in parser.valid_operations
        assert 'Read' in parser.valid_operations
        assert 'CreateChart' in parser.valid_operations
        assert 'CreatePivotTable' in parser.valid_operations


class TestResponseParserJSONExtraction:
    """Test JSON extraction from responses"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_extract_json_clean(self, parser):
        """Test extracting clean JSON"""
        response = '{"actions": [{"name": "Write", "args": {"range": "A1", "value": "test"}}]}'
        
        result = parser._extract_json(response)
        
        assert result is not None
        assert 'actions' in result
        assert len(result['actions']) == 1
    
    def test_extract_json_with_markdown_code_block(self, parser):
        """Test extracting JSON from markdown code block"""
        response = '''```json
{
  "actions": [
    {"name": "Write", "args": {"range": "A1", "value": "hello"}}
  ]
}
```'''
        
        result = parser._extract_json(response)
        
        assert result is not None
        assert 'actions' in result
    
    def test_extract_json_with_text_before_and_after(self, parser):
        """Test extracting JSON with surrounding text"""
        response = '''Here is the plan:

{"actions": [{"name": "CreateSheet", "args": {"name": "Summary"}}]}

Hope this helps!'''
        
        result = parser._extract_json(response)
        
        assert result is not None
        assert 'actions' in result
    
    def test_extract_json_no_valid_json(self, parser):
        """Test extraction when no valid JSON present"""
        response = "This is just plain text without JSON"
        
        result = parser._extract_json(response)
        
        assert result is None
    
    def test_extract_json_malformed(self, parser):
        """Test extraction with malformed JSON"""
        response = '{"actions": [{"name": "Write", "args": }]}'
        
        result = parser._extract_json(response)
        
        assert result is None


class TestResponseParserActionsParsing:
    """Test parsing actions"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_parse_actions_single_action(self, parser):
        """Test parsing single action"""
        response = {
            'actions': [
                {
                    'id': 'a1',
                    'name': 'Write',
                    'args': {'range': 'A1', 'value': 'Hello'}
                }
            ]
        }
        
        result = parser._parse_actions(response)
        
        assert result['status'] == 'completed'
        assert 'actions' in result
        assert len(result['actions']['actions']) == 1
        assert result['actions']['actions'][0]['name'] == 'Write'
    
    def test_parse_actions_multiple_actions(self, parser):
        """Test parsing multiple actions"""
        response = {
            'actions': [
                {'id': 'a1', 'name': 'Write', 'args': {}},
                {'id': 'a2', 'name': 'CreateChart', 'args': {}},
                {'id': 'a3', 'name': 'Sort', 'args': {}}
            ]
        }
        
        result = parser._parse_actions(response)
        
        assert result['status'] == 'completed'
        assert len(result['actions']['actions']) == 3
    
    def test_parse_actions_with_dependencies(self, parser):
        """Test parsing actions with dependencies"""
        response = {
            'actions': [
                {'id': 'a1', 'name': 'Write', 'args': {}, 'deps': []},
                {'id': 'a2', 'name': 'CreateChart', 'args': {}, 'deps': ['a1']}
            ]
        }
        
        result = parser._parse_actions(response)
        
        assert result['status'] == 'completed'
        assert result['actions']['actions'][1]['deps'] == ['a1']
    
    def test_parse_actions_empty_list(self, parser):
        """Test parsing empty actions list"""
        response = {'actions': []}
        
        result = parser._parse_actions(response)
        
        assert result['status'] == 'completed'
        assert result['actions']['actions'] == []
    
    def test_parse_actions_with_invalid_operation(self, parser):
        """Test parsing with invalid operation name"""
        response = {
            'actions': [
                {'id': 'a1', 'name': 'InvalidOp', 'args': {}}
            ]
        }
        
        result = parser._parse_actions(response)
        
        # Should handle gracefully - either filter out or include with warning
        assert 'actions' in result or 'error' in result


class TestResponseParserClarificationParsing:
    """Test parsing clarification requests"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_parse_clarification_simple(self, parser):
        """Test parsing simple clarification"""
        clarification = {'question': "Which column should I use for the chart?"}
        
        result = parser._parse_clarification(clarification)
        
        assert result['status'] == 'needs_clarification'
        assert 'clarification' in result
        assert result['clarification']['question'] == "Which column should I use for the chart?"
    
    def test_parse_clarification_dict(self, parser):
        """Test parsing clarification as dict"""
        clarification = {
            'question': 'Select chart type?',
            'options': ['bar', 'line', 'pie']
        }
        
        result = parser._parse_clarification(clarification)
        
        assert result['status'] == 'needs_clarification'
        assert 'clarification' in result
        assert result['clarification']['question'] == 'Select chart type?'
        assert result['clarification']['options'] == ['bar', 'line', 'pie']
    
    def test_parse_clarification_empty(self, parser):
        """Test parsing empty clarification"""
        clarification = {}
        
        result = parser._parse_clarification(clarification)
        
        assert result['status'] == 'needs_clarification'
        assert 'clarification' in result
        assert result['clarification']['question'] == 'Need more information'


class TestResponseParserFullParsing:
    """Test complete parsing flow"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_parse_complete_actions_response(self, parser):
        """Test parsing complete actions response"""
        llm_response = json.dumps({
            'actions': [
                {
                    'id': 'a1',
                    'name': 'Write',
                    'args': {'range': 'A1', 'value': 'Total'}
                },
                {
                    'id': 'a2',
                    'name': 'CreateChart',
                    'args': {
                        'type': 'bar',
                        'dataRange': 'A1:B10'
                    },
                    'deps': ['a1']
                }
            ]
        })
        
        result = parser.parse(llm_response)
        
        assert result['status'] == 'completed'
        assert len(result['actions']['actions']) == 2
        assert result['actions']['actions'][0]['name'] == 'Write'
        assert result['actions']['actions'][1]['deps'] == ['a1']
    
    def test_parse_complete_clarification_response(self, parser):
        """Test parsing complete clarification response"""
        llm_response = json.dumps({
            'clarification': {
                'question': 'Which sheet should I use?',
                'options': ['Sheet1', 'Sheet2']
            },
            'actions': None
        })
        
        result = parser.parse(llm_response)
        
        assert result['status'] == 'needs_clarification'
        assert 'clarification' in result
        assert result['clarification']['question'] == 'Which sheet should I use?'
    
    def test_parse_response_with_markdown(self, parser):
        """Test parsing response with markdown formatting"""
        llm_response = '''Here's the plan:

```json
{
  "actions": [
    {
      "id": "a1",
      "name": "CreateSheet",
      "args": {"name": "Report"}
    }
  ]
}
```

This will create a new sheet.'''
        
        result = parser.parse(llm_response)
        
        assert result['status'] == 'completed'
        assert len(result['actions']['actions']) == 1
    
    def test_parse_invalid_response(self, parser):
        """Test parsing invalid response"""
        llm_response = "This response has no JSON"
        
        with pytest.raises(ValueError, match="No valid JSON found"):
            parser.parse(llm_response)
    
    def test_parse_response_missing_required_fields(self, parser):
        """Test parsing response missing required fields"""
        llm_response = json.dumps({
            'status': 'success'
            # Missing both 'actions' and 'clarification'
        })
        
        with pytest.raises(ValueError, match="either 'actions' or 'clarification'"):
            parser.parse(llm_response)


class TestResponseParserValidation:
    """Test action validation"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_validate_action_valid(self, parser):
        """Test validating valid action"""
        action = {
            'id': 'a1',
            'name': 'Write',
            'args': {'range': 'A1', 'value': 'test'}
        }
        
        result = parser._validate_action(action)
        
        assert isinstance(result, dict)
        assert result['id'] == 'a1'
        assert result['name'] == 'Write'
        assert 'deps' in result  # Should be added if missing
    
    def test_validate_action_missing_id(self, parser):
        """Test validating action without ID"""
        action = {
            'name': 'Write',
            'args': {}
        }
        
        with pytest.raises(ValueError, match="missing 'id'"):
            parser._validate_action(action)
    
    def test_validate_action_missing_name(self, parser):
        """Test validating action without name"""
        action = {
            'id': 'a1',
            'args': {}
        }
        
        with pytest.raises(ValueError, match="missing 'name'"):
            parser._validate_action(action)
    
    def test_validate_action_invalid_name(self, parser):
        """Test validating action with invalid operation name"""
        action = {
            'id': 'a1',
            'name': 'NonExistentOperation',
            'args': {}
        }
        
        # Invalid operation logs warning but doesn't raise (backend will handle)
        result = parser._validate_action(action)
        assert isinstance(result, dict)
        assert result['name'] == 'NonExistentOperation'
    
    def test_validate_action_missing_args(self, parser):
        """Test validating action without args"""
        action = {
            'id': 'a1',
            'name': 'Write'
        }
        
        with pytest.raises(ValueError, match="missing 'args'"):
            parser._validate_action(action)


class TestResponseParserYAMLGeneration:
    """Test YAML preview generation"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_generate_yaml_preview(self, parser):
        """Test generating YAML preview from actions"""
        # Pass action_package format (what _parse_actions returns under 'actions' key)
        action_package = {
            'version': '1.0',
            'actions': [
                {
                    'id': 'a1',
                    'name': 'Write',
                    'args': {'range': 'A1', 'value': 'Hello'},
                    'description': 'Write value'
                }
            ],
            'safety': {
                'requiresConfirmation': False,
                'riskLevel': 'low'
            }
        }
        
        yaml_str = parser.generate_yaml_preview(action_package)
        
        assert isinstance(yaml_str, str)
        assert 'actions' in yaml_str
        assert 'Write' in yaml_str
    
    def test_generate_yaml_preview_empty_actions(self, parser):
        """Test generating YAML with empty actions"""
        action_package = {
            'version': '1.0',
            'actions': [],
            'safety': {}
        }
        
        yaml_str = parser.generate_yaml_preview(action_package)
        
        assert isinstance(yaml_str, str)
        assert 'actions' in yaml_str
    
    def test_generate_yaml_preview_with_metadata(self, parser):
        """Test generating YAML with metadata"""
        action_package = {
            'version': '1.0',
            'actions': [
                {
                    'id': 'a1',
                    'name': 'Write',
                    'args': {},
                    'description': 'Write operation'
                }
            ],
            'safety': {'riskLevel': 'low'},
            'metadata': {
                'model_used': 'gemini:flash',
                'tokens': {'total': 100}
            }
        }
        
        yaml_str = parser.generate_yaml_preview(action_package)
        
        assert isinstance(yaml_str, str)
        assert 'Write' in yaml_str
    
    def test_generate_yaml_preview_with_long_string_args(self, parser):
        """Test generating YAML with long string arguments (tests line 287)"""
        action_package = {
            'version': '1.0',
            'actions': [
                {
                    'id': 'a1',
                    'name': 'Write',
                    'args': {
                        'range': 'A1',
                        'value': 'This is a very long string that should be truncated in the preview because it exceeds 50 characters'
                    },
                    'description': 'Write operation'
                }
            ],
            'safety': {}
        }
        
        yaml_str = parser.generate_yaml_preview(action_package)
        
        assert isinstance(yaml_str, str)
        assert '...' in yaml_str  # Should contain truncation marker
    
    def test_generate_yaml_preview_with_long_list_args(self, parser):
        """Test generating YAML with long list arguments (tests line 289)"""
        action_package = {
            'version': '1.0',
            'actions': [
                {
                    'id': 'a1',
                    'name': 'Write',
                    'args': {
                        'range': 'A1',
                        'values': ['item1', 'item2', 'item3', 'item4', 'item5', 'item6', 'item7']
                    },
                    'description': 'Write operation'
                }
            ],
            'safety': {}
        }
        
        yaml_str = parser.generate_yaml_preview(action_package)
        
        assert isinstance(yaml_str, str)
        assert 'items' in yaml_str  # Should show item count
    
    def test_generate_yaml_preview_error_handling(self, parser):
        """Test YAML preview error handling (tests lines 269-271)"""
        # Pass invalid data that will cause an exception
        invalid_package = None
        
        yaml_str = parser.generate_yaml_preview(invalid_package)
        
        assert isinstance(yaml_str, str)
        assert 'Error' in yaml_str


class TestResponseParserSafetyParsing:
    """Test safety parsing with different action types"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_parse_safety_with_destructive_ops(self, parser):
        """Test safety parsing with destructive operations (tests lines 221, 226, 233)"""
        actions = [
            {'id': 'a1', 'name': 'DeleteSheet', 'args': {}},
            {'id': 'a2', 'name': 'Write', 'args': {}}
        ]
        safety_data = {}
        
        result = parser._parse_safety(safety_data, actions)
        
        assert result['requiresConfirmation'] is True
        assert result['riskLevel'] == 'high'
        assert 'DeleteSheet' in result['potentialDestructiveOps']
        assert len(result['warnings']) > 0
        assert any('destructive' in warning.lower() for warning in result['warnings'])
    
    def test_parse_safety_with_medium_risk_ops(self, parser):
        """Test safety parsing with medium risk operations (tests line 226)"""
        actions = [
            {'id': 'a1', 'name': 'Sort', 'args': {}},
            {'id': 'a2', 'name': 'Write', 'args': {}}
        ]
        safety_data = {}
        
        result = parser._parse_safety(safety_data, actions)
        
        assert result['riskLevel'] == 'medium'
    
    def test_parse_safety_with_filter_op(self, parser):
        """Test safety parsing with Filter operation (tests line 226)"""
        actions = [
            {'id': 'a1', 'name': 'Filter', 'args': {}}
        ]
        safety_data = {}
        
        result = parser._parse_safety(safety_data, actions)
        
        assert result['riskLevel'] == 'medium'
    
    def test_parse_safety_with_replaceall_op(self, parser):
        """Test safety parsing with ReplaceAll operation (tests lines 226, 233)"""
        actions = [
            {'id': 'a1', 'name': 'ReplaceAll', 'args': {}}
        ]
        safety_data = {}
        
        result = parser._parse_safety(safety_data, actions)
        
        # ReplaceAll is both medium risk and destructive
        assert result['riskLevel'] in ['medium', 'high']
        assert result['requiresConfirmation'] is True
        assert 'ReplaceAll' in result['potentialDestructiveOps']
    
    def test_parse_safety_with_safe_ops(self, parser):
        """Test safety parsing with only safe operations"""
        actions = [
            {'id': 'a1', 'name': 'Read', 'args': {}},
            {'id': 'a2', 'name': 'Write', 'args': {}}
        ]
        safety_data = {}
        
        result = parser._parse_safety(safety_data, actions)
        
        assert result['requiresConfirmation'] is False
        assert result['riskLevel'] == 'low'
        assert len(result['potentialDestructiveOps']) == 0


class TestResponseParserDependencyValidation:
    """Test dependency validation"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_validate_dependencies_valid(self, parser):
        """Test validating valid dependencies"""
        actions = [
            {'id': 'a1', 'name': 'Write', 'args': {}, 'deps': []},
            {'id': 'a2', 'name': 'Read', 'args': {}, 'deps': ['a1']},
            {'id': 'a3', 'name': 'Sort', 'args': {}, 'deps': ['a1', 'a2']}
        ]
        
        result = parser.validate_dependencies(actions)
        
        assert result is True
    
    def test_validate_dependencies_invalid_id(self, parser):
        """Test validating with invalid dependency ID (tests lines 309-311)"""
        actions = [
            {'id': 'a1', 'name': 'Write', 'args': {}, 'deps': []},
            {'id': 'a2', 'name': 'Read', 'args': {}, 'deps': ['a99']}  # Invalid ID
        ]
        
        result = parser.validate_dependencies(actions)
        
        assert result is False
    
    def test_validate_dependencies_circular(self, parser):
        """Test validating circular dependencies (tests lines 314-338)"""
        actions = [
            {'id': 'a1', 'name': 'Write', 'args': {}, 'deps': ['a2']},
            {'id': 'a2', 'name': 'Read', 'args': {}, 'deps': ['a1']}  # Circular
        ]
        
        result = parser.validate_dependencies(actions)
        
        assert result is False
    
    def test_validate_dependencies_self_circular(self, parser):
        """Test validating self-referencing circular dependency"""
        actions = [
            {'id': 'a1', 'name': 'Write', 'args': {}, 'deps': ['a1']}  # Self reference
        ]
        
        result = parser.validate_dependencies(actions)
        
        assert result is False
    
    def test_validate_dependencies_complex_circular(self, parser):
        """Test validating complex circular dependencies"""
        actions = [
            {'id': 'a1', 'name': 'Write', 'args': {}, 'deps': ['a2']},
            {'id': 'a2', 'name': 'Read', 'args': {}, 'deps': ['a3']},
            {'id': 'a3', 'name': 'Sort', 'args': {}, 'deps': ['a1']}  # a1 -> a2 -> a3 -> a1
        ]
        
        result = parser.validate_dependencies(actions)
        
        assert result is False
    
    def test_validate_dependencies_no_deps(self, parser):
        """Test validating actions with no dependencies"""
        actions = [
            {'id': 'a1', 'name': 'Write', 'args': {}},  # No deps key
            {'id': 'a2', 'name': 'Read', 'args': {}}
        ]
        
        result = parser.validate_dependencies(actions)
        
        assert result is True
    
    def test_validate_dependencies_empty_list(self, parser):
        """Test validating empty actions list"""
        actions = []
        
        result = parser.validate_dependencies(actions)
        
        assert result is True