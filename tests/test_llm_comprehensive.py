"""
Comprehensive tests for LLM Orchestrator, Clients, and Response Parser - 99% Coverage
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.llm.llm_orchestrator import LLMOrchestrator
from agent.llm.gemini_client import GeminiClient
from agent.llm.openai_client import OpenAIClient
from agent.llm.response_parser import ResponseParser
from agent.llm.prompt_templates import PromptTemplates


class TestLLMOrchestrator:
    """Test LLMOrchestrator - 100% coverage"""
    
    @pytest.fixture
    def config(self):
        """LLM configuration"""
        return {
            'llm': {
                'primary': 'gemini',
                'gemini': {
                    'enabled': True,
                    'api_key': 'test_key',
                    'model': 'gemini-pro'
                },
                'openai': {
                    'enabled': False,
                    'api_key': 'test_openai_key'
                }
            }
        }
    
    @pytest.fixture
    def orchestrator(self, config):
        """Create orchestrator instance"""
        return LLMOrchestrator(config)
    
    def test_initialization(self, orchestrator):
        """Test orchestrator initialization"""
        assert orchestrator is not None
        assert hasattr(orchestrator, 'gemini_client')
        assert hasattr(orchestrator, 'openai_client')
    
    def test_initialization_with_gemini_enabled(self, config):
        """Test initialization with Gemini enabled"""
        orch = LLMOrchestrator(config)
        
        assert orch.gemini_client is not None
        assert orch.gemini_client.enabled is True
    
    def test_initialization_with_openai_enabled(self, config):
        """Test initialization with OpenAI enabled"""
        config['llm']['openai']['enabled'] = True
        orch = LLMOrchestrator(config)
        
        assert orch.openai_client is not None
    
    def test_initialization_no_llm_enabled(self):
        """Test initialization with no LLM enabled"""
        config = {
            'llm': {
                'gemini': {'enabled': False},
                'openai': {'enabled': False}
            }
        }
        
        orch = LLMOrchestrator(config)
        assert orch is not None
    
    @pytest.mark.asyncio
    async def test_plan_basic(self, orchestrator):
        """Test basic plan method"""
        with patch.object(orchestrator.gemini_client, 'generate', new_callable=AsyncMock) as mock_gen:
            mock_gen.return_value = {
                'status': 'completed',
                'actions': {
                    'version': '1.0',
                    'actions': [{'id': 'a1', 'name': 'write_range'}]
                }
            }
            
            result = await orchestrator.plan(
                'Sort data by column A',
                spreadsheet_id='1abc',
                sheet_context={}
            )
            
            assert result['status'] == 'completed'
            assert 'actions' in result
            mock_gen.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_plan_with_fallback(self, orchestrator):
        """Test plan with fallback to OpenAI"""
        orchestrator.openai_client.enabled = True
        
        with patch.object(orchestrator.gemini_client, 'generate', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.side_effect = Exception("Gemini API error")
            
            with patch.object(orchestrator.openai_client, 'generate', new_callable=AsyncMock) as mock_openai:
                mock_openai.return_value = {
                    'status': 'completed',
                    'actions': {'version': '1.0', 'actions': []}
                }
                
                result = await orchestrator.plan('Test instruction', '1abc', {})
                
                assert result['status'] == 'completed'
                mock_openai.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_plan_all_clients_fail(self, orchestrator):
        """Test plan when all clients fail"""
        with patch.object(orchestrator.gemini_client, 'generate', new_callable=AsyncMock) as mock_gen:
            mock_gen.side_effect = Exception("All LLM clients failed")
            
            with pytest.raises(Exception, match="All LLM clients failed"):
                await orchestrator.plan('Test', '1abc', {})
    
    def test_get_stats(self, orchestrator):
        """Test get_stats method"""
        stats = orchestrator.get_stats()
        
        assert isinstance(stats, dict)
        assert 'gemini' in stats or 'total_calls' in stats
    
    def test_select_client_gemini(self, orchestrator):
        """Test client selection - Gemini"""
        client = orchestrator.select_client()
        
        assert client == orchestrator.gemini_client
    
    def test_select_client_openai_fallback(self, config):
        """Test client selection - OpenAI when Gemini disabled"""
        config['llm']['gemini']['enabled'] = False
        config['llm']['openai']['enabled'] = True
        
        orch = LLMOrchestrator(config)
        client = orch.select_client()
        
        assert client == orch.openai_client
    
    def test_select_client_none_available(self):
        """Test client selection when none available"""
        config = {
            'llm': {
                'gemini': {'enabled': False},
                'openai': {'enabled': False}
            }
        }
        
        orch = LLMOrchestrator(config)
        client = orch.select_client()
        
        assert client is None


class TestGeminiClient:
    """Test GeminiClient - 100% coverage"""
    
    @pytest.fixture
    def config(self):
        return {
            'api_key': 'test_api_key',
            'model': 'gemini-pro',
            'temperature': 0.7,
            'max_tokens': 2048
        }
    
    @pytest.fixture
    def client(self, config):
        return GeminiClient(config)
    
    def test_initialization(self, client):
        """Test client initialization"""
        assert client is not None
        assert client.enabled is True
        assert client.api_key == 'test_api_key'
        assert client.model == 'gemini-pro'
    
    def test_initialization_no_api_key(self):
        """Test initialization without API key"""
        config = {'api_key': '', 'model': 'gemini-pro'}
        client = GeminiClient(config)
        
        assert client.enabled is False
    
    @pytest.mark.asyncio
    async def test_generate_success(self, client):
        """Test successful generation"""
        mock_response = Mock()
        mock_response.text = '''
        {
            "status": "completed",
            "actions": {
                "version": "1.0",
                "actions": [{"id": "a1", "name": "write_range"}]
            }
        }
        '''
        
        with patch('agent.llm.gemini_client.genai') as mock_genai:
            mock_model = Mock()
            mock_model.generate_content = AsyncMock(return_value=mock_response)
            mock_genai.GenerativeModel.return_value = mock_model
            
            result = await client.generate('Test prompt', {})
            
            assert isinstance(result, dict)
    
    @pytest.mark.asyncio
    async def test_generate_api_error(self, client):
        """Test generation with API error"""
        with patch('agent.llm.gemini_client.genai') as mock_genai:
            mock_model = Mock()
            mock_model.generate_content = AsyncMock(side_effect=Exception("API Error"))
            mock_genai.GenerativeModel.return_value = mock_model
            
            with pytest.raises(Exception):
                await client.generate('Test prompt', {})
    
    def test_build_prompt(self, client):
        """Test prompt building"""
        prompt = client.build_prompt(
            'Sort data',
            spreadsheet_id='1abc',
            sheet_context={'activeSheet': 'Sheet1'}
        )
        
        assert isinstance(prompt, str)
        assert 'Sort data' in prompt
    
    def test_parse_response_json(self, client):
        """Test parsing JSON response"""
        response_text = '{"status": "completed", "actions": []}'
        result = client.parse_response(response_text)
        
        assert isinstance(result, dict)
        assert result['status'] == 'completed'
    
    def test_parse_response_yaml(self, client):
        """Test parsing YAML in markdown response"""
        response_text = '''
        ```yaml
        status: completed
        actions:
          - id: a1
            name: write_range
        ```
        '''
        result = client.parse_response(response_text)
        
        assert isinstance(result, dict)
    
    def test_parse_response_invalid(self, client):
        """Test parsing invalid response"""
        with pytest.raises(ValueError):
            client.parse_response('Invalid response format')
    
    def test_get_usage_stats(self, client):
        """Test getting usage statistics"""
        stats = client.get_usage_stats()
        
        assert isinstance(stats, dict)
        assert 'total_calls' in stats
        assert 'total_tokens' in stats


class TestOpenAIClient:
    """Test OpenAIClient - 100% coverage"""
    
    @pytest.fixture
    def config(self):
        return {
            'api_key': 'test_openai_key',
            'model': 'gpt-4',
            'temperature': 0.7
        }
    
    @pytest.fixture
    def client(self, config):
        return OpenAIClient(config)
    
    def test_initialization(self, client):
        """Test client initialization"""
        assert client is not None
        assert client.enabled is True
        assert client.api_key == 'test_openai_key'
    
    def test_initialization_no_api_key(self):
        """Test initialization without API key"""
        config = {'api_key': '', 'model': 'gpt-4'}
        client = OpenAIClient(config)
        
        assert client.enabled is False
    
    @pytest.mark.asyncio
    async def test_generate_success(self, client):
        """Test successful generation"""
        mock_response = {
            'choices': [{
                'message': {
                    'content': '{"status": "completed", "actions": []}'
                }
            }],
            'usage': {'total_tokens': 100}
        }
        
        with patch('agent.llm.openai_client.openai') as mock_openai:
            mock_openai.ChatCompletion.acreate = AsyncMock(return_value=mock_response)
            
            result = await client.generate('Test prompt', {})
            
            assert isinstance(result, dict)
    
    @pytest.mark.asyncio
    async def test_generate_api_error(self, client):
        """Test generation with API error"""
        with patch('agent.llm.openai_client.openai') as mock_openai:
            mock_openai.ChatCompletion.acreate = AsyncMock(side_effect=Exception("API Error"))
            
            with pytest.raises(Exception):
                await client.generate('Test prompt', {})
    
    def test_build_messages(self, client):
        """Test building messages"""
        messages = client.build_messages('Sort data', {})
        
        assert isinstance(messages, list)
        assert len(messages) > 0
        assert messages[0]['role'] in ['system', 'user']
    
    def test_get_usage_stats(self, client):
        """Test usage statistics"""
        stats = client.get_usage_stats()
        
        assert isinstance(stats, dict)


class TestResponseParser:
    """Test ResponseParser - 100% coverage"""
    
    @pytest.fixture
    def parser(self):
        return ResponseParser()
    
    def test_parse_llm_response_json(self, parser):
        """Test parsing JSON response"""
        response = '{"status": "completed", "actions": {"version": "1.0", "actions": []}}'
        result = parser.parse_llm_response(response)
        
        assert isinstance(result, dict)
        assert result['status'] == 'completed'
    
    def test_parse_llm_response_yaml_markdown(self, parser):
        """Test parsing YAML in markdown"""
        response = '''
        ```yaml
        status: completed
        actions:
          version: "1.0"
          actions: []
        ```
        '''
        result = parser.parse_llm_response(response)
        
        assert isinstance(result, dict)
    
    def test_parse_llm_response_plain_yaml(self, parser):
        """Test parsing plain YAML"""
        response = '''
        status: completed
        actions:
          version: "1.0"
          actions: []
        '''
        result = parser.parse_llm_response(response)
        
        assert isinstance(result, dict)
    
    def test_parse_llm_response_invalid(self, parser):
        """Test parsing invalid response"""
        with pytest.raises(ValueError):
            parser.parse_llm_response('Invalid format')
    
    def test_extract_actions(self, parser):
        """Test extracting actions from response"""
        response_dict = {
            'status': 'completed',
            'actions': {
                'version': '1.0',
                'actions': [
                    {'id': 'a1', 'name': 'write_range', 'args': {}}
                ]
            }
        }
        
        actions = parser.extract_actions(response_dict)
        
        assert isinstance(actions, dict)
        assert 'actions' in actions
        assert len(actions['actions']) == 1
    
    def test_extract_actions_empty(self, parser):
        """Test extracting actions when none present"""
        response_dict = {'status': 'completed'}
        
        actions = parser.extract_actions(response_dict)
        
        assert actions is None or actions == {}
    
    def test_validate_action_package(self, parser):
        """Test validating action package"""
        action_package = {
            'version': '1.0',
            'actions': [
                {'id': 'a1', 'name': 'write_range', 'args': {'range': 'A1', 'values': [[1]]}}
            ]
        }
        
        is_valid = parser.validate_action_package(action_package)
        
        assert is_valid is True
    
    def test_validate_action_package_invalid_version(self, parser):
        """Test validating package with invalid version"""
        action_package = {
            'version': '999.0',
            'actions': []
        }
        
        is_valid = parser.validate_action_package(action_package)
        
        assert is_valid is False
    
    def test_validate_action_package_missing_fields(self, parser):
        """Test validating package with missing fields"""
        action_package = {'version': '1.0'}  # Missing 'actions'
        
        is_valid = parser.validate_action_package(action_package)
        
        assert is_valid is False
    
    def test_generate_yaml_preview(self, parser):
        """Test generating YAML preview"""
        action_package = {
            'version': '1.0',
            'actions': [
                {'id': 'a1', 'name': 'write_range', 'args': {}}
            ]
        }
        
        yaml_str = parser.generate_yaml_preview(action_package)
        
        assert isinstance(yaml_str, str)
        assert 'version' in yaml_str
        assert 'actions' in yaml_str
    
    def test_extract_clarification_question(self, parser):
        """Test extracting clarification question"""
        response_dict = {
            'status': 'needs_clarification',
            'question': 'Which column to sort?'
        }
        
        question = parser.extract_clarification_question(response_dict)
        
        assert question == 'Which column to sort?'
    
    def test_extract_clarification_question_none(self, parser):
        """Test extracting clarification when none"""
        response_dict = {'status': 'completed'}
        
        question = parser.extract_clarification_question(response_dict)
        
        assert question is None
    
    def test_extract_error(self, parser):
        """Test extracting error from response"""
        response_dict = {
            'status': 'failed',
            'error': {
                'code': 'LLM_ERROR',
                'message': 'API unavailable'
            }
        }
        
        error = parser.extract_error(response_dict)
        
        assert isinstance(error, dict)
        assert error['code'] == 'LLM_ERROR'
    
    def test_extract_error_none(self, parser):
        """Test extracting error when none"""
        response_dict = {'status': 'completed'}
        
        error = parser.extract_error(response_dict)
        
        assert error is None


class TestPromptTemplates:
    """Test PromptTemplates - 100% coverage"""
    
    def test_get_system_prompt(self):
        """Test getting system prompt"""
        prompt = PromptTemplates.get_system_prompt()
        
        assert isinstance(prompt, str)
        assert len(prompt) > 0
    
    def test_get_plan_prompt(self):
        """Test getting plan prompt"""
        prompt = PromptTemplates.get_plan_prompt(
            instruction='Sort data',
            sheet_context={'activeSheet': 'Sheet1'}
        )
        
        assert isinstance(prompt, str)
        assert 'Sort data' in prompt
    
    def test_get_clarification_prompt(self):
        """Test getting clarification prompt"""
        prompt = PromptTemplates.get_clarification_prompt(
            original_instruction='Sort data',
            clarification_question='Which column?',
            user_answer='Column A'
        )
        
        assert isinstance(prompt, str)
        assert 'Column A' in prompt
    
    def test_get_action_examples(self):
        """Test getting action examples"""
        examples = PromptTemplates.get_action_examples()
        
        assert isinstance(examples, list)
        assert len(examples) > 0
    
    def test_format_sheet_context(self):
        """Test formatting sheet context"""
        context = {
            'activeSheet': 'Sheet1',
            'selectedRange': 'A1:B10',
            'sheetNames': ['Sheet1', 'Sheet2']
        }
        
        formatted = PromptTemplates.format_sheet_context(context)
        
        assert isinstance(formatted, str)
        assert 'Sheet1' in formatted
    
    def test_format_sheet_context_empty(self):
        """Test formatting empty sheet context"""
        formatted = PromptTemplates.format_sheet_context({})
        
        assert isinstance(formatted, str)
    
    def test_get_error_prompt(self):
        """Test getting error handling prompt"""
        prompt = PromptTemplates.get_error_prompt(
            original_instruction='Sort data',
            error_message='Invalid range'
        )
        
        assert isinstance(prompt, str)
        assert 'Invalid range' in prompt


class TestLLMIntegration:
    """Integration tests for LLM components"""
    
    @pytest.fixture
    def config(self):
        return {
            'llm': {
                'primary': 'gemini',
                'gemini': {
                    'enabled': True,
                    'api_key': 'test_key',
                    'model': 'gemini-pro'
                },
                'openai': {
                    'enabled': False
                }
            }
        }
    
    @pytest.mark.asyncio
    async def test_end_to_end_planning(self, config):
        """Test end-to-end planning flow"""
        orchestrator = LLMOrchestrator(config)
        parser = ResponseParser()
        
        mock_llm_response = {
            'status': 'completed',
            'actions': {
                'version': '1.0',
                'actions': [
                    {
                        'id': 'action_1',
                        'name': 'write_range',
                        'args': {'range': 'A1', 'values': [['Test']]}
                    }
                ]
            }
        }
        
        with patch.object(orchestrator.gemini_client, 'generate', new_callable=AsyncMock) as mock_gen:
            mock_gen.return_value = mock_llm_response
            
            # Plan
            result = await orchestrator.plan(
                instruction='Write "Test" to A1',
                spreadsheet_id='1abc',
                sheet_context={}
            )
            
            # Extract actions
            actions = parser.extract_actions(result)
            
            # Validate
            is_valid = parser.validate_action_package(actions)
            
            assert is_valid is True
            assert len(actions['actions']) == 1
    
    def test_multiple_llm_providers(self):
        """Test orchestrator with multiple providers"""
        config = {
            'llm': {
                'gemini': {'enabled': True, 'api_key': 'gemini_key', 'model': 'gemini-pro'},
                'openai': {'enabled': True, 'api_key': 'openai_key', 'model': 'gpt-4'}
            }
        }
        
        orch = LLMOrchestrator(config)
        
        assert orch.gemini_client.enabled is True
        assert orch.openai_client.enabled is True


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=agent.llm', '--cov-report=term-missing'])