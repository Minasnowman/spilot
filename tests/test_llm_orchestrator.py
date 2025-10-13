"""
Comprehensive tests for LLM Orchestrator
Target: 95%+ coverage for llm_orchestrator.py
"""

import pytest
import pytest_asyncio
import asyncio
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import sys
from pathlib import Path
import yaml
import tempfile
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.llm.llm_orchestrator import LLMOrchestrator


class TestLLMOrchestratorInitialization:
    """Test orchestrator initialization"""
    
    def test_init_with_default_config(self):
        """Test initialization with default config path"""
        config_data = {
            'gemini': {
                'enabled': True,
                'api_key_env': 'GEMINI_API_KEY',
                'models': {'flash': {}, 'pro': {}}
            },
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch.dict(os.environ, {}, clear=True):
                with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini, \
                     patch('agent.llm.llm_orchestrator.OpenAIClient') as mock_openai:
                    # Mock to prevent actual API calls
                    mock_gemini.return_value = Mock(enabled=False)
                    mock_openai.return_value = Mock(enabled=False)
                    
                    orchestrator = LLMOrchestrator(config_path=temp_path)
                    
                    assert orchestrator is not None
                    assert 'total_requests' in orchestrator.stats
                    assert orchestrator.parser is not None
        finally:
            os.unlink(temp_path)
    
    def test_init_with_none_config_uses_default_path(self):
        """Test initialization with None uses default config path"""
        # This tests line 35: default config path assignment
        default_config_path = Path(__file__).parent.parent / 'agent' / 'config' / 'llm_config.yaml'
        
        with patch('agent.llm.llm_orchestrator.open', create=True) as mock_open:
            mock_open.return_value.__enter__.return_value.read.return_value = yaml.dump({
                'gemini': {'enabled': False},
                'openai': {'enabled': False},
                'fallback_chain': {'chain': []}
            })
            
            with patch('yaml.safe_load') as mock_yaml:
                mock_yaml.return_value = {
                    'gemini': {'enabled': False},
                    'openai': {'enabled': False},
                    'fallback_chain': {'chain': []}
                }
                
                orchestrator = LLMOrchestrator(config_path=None)
                
                assert orchestrator is not None
                # Verify that default path was used
                call_args = mock_open.call_args
                assert call_args is not None
    
    def test_init_with_custom_config_path(self):
        """Test initialization with custom config path"""
        # Create temp config file
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            assert orchestrator.config == config_data
        finally:
            os.unlink(temp_path)
    
    def test_gemini_client_initialization_success(self):
        """Test successful Gemini client initialization"""
        config_data = {
            'gemini': {
                'enabled': True,
                'api_key_env': 'GEMINI_API_KEY',
                'models': {'flash': {}, 'pro': {}}
            },
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
                with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                    mock_gemini.return_value = Mock()
                    orchestrator = LLMOrchestrator(config_path=temp_path)
                    
                    assert orchestrator.gemini_client is not None
                    mock_gemini.assert_called_once()
        finally:
            os.unlink(temp_path)
    
    def test_gemini_client_initialization_failure(self):
        """Test Gemini client initialization failure handling"""
        config_data = {
            'gemini': {'enabled': True, 'api_key_env': 'GEMINI_API_KEY'},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_gemini.side_effect = Exception("Init failed")
                orchestrator = LLMOrchestrator(config_path=temp_path)
                
                assert orchestrator.gemini_client is None
        finally:
            os.unlink(temp_path)
    
    def test_openai_client_initialization_success(self):
        """Test successful OpenAI client initialization"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': True, 'api_key_env': 'OPENAI_API_KEY'},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch.dict(os.environ, {'OPENAI_API_KEY': 'test_key'}):
                with patch('agent.llm.llm_orchestrator.OpenAIClient') as mock_openai:
                    mock_openai.return_value = Mock()
                    orchestrator = LLMOrchestrator(config_path=temp_path)
                    
                    assert orchestrator.openai_client is not None
        finally:
            os.unlink(temp_path)
    
    def test_openai_client_initialization_failure(self):
        """Test OpenAI client initialization failure handling"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': True, 'api_key_env': 'OPENAI_API_KEY'},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.OpenAIClient') as mock_openai:
                mock_openai.side_effect = Exception("OpenAI init failed")
                orchestrator = LLMOrchestrator(config_path=temp_path)
                
                assert orchestrator.openai_client is None
        finally:
            os.unlink(temp_path)


class TestLLMOrchestratorPlanning:
    """Test planning method"""
    
    @pytest.fixture
    def mock_orchestrator(self):
        """Create orchestrator with mocked dependencies"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            yield orchestrator
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_plan_success(self, mock_orchestrator):
        """Test successful planning"""
        with patch.object(mock_orchestrator, '_execute_fallback_chain', new_callable=AsyncMock) as mock_chain:
            mock_chain.return_value = {
                'status': 'completed',
                'actions': [{'id': 'a1', 'name': 'Write', 'args': {}}],
                'tokens': {'total': 100}
            }
            
            result = await mock_orchestrator.plan(
                instruction="Create a chart",
                context={'spreadsheet_id': 'test123'}
            )
            
            assert result['status'] == 'completed'
            assert 'actions' in result
            assert mock_orchestrator.stats['successful_requests'] == 1
            assert mock_orchestrator.stats['total_tokens'] == 100
    
    @pytest.mark.asyncio
    async def test_plan_with_conversation_history(self, mock_orchestrator):
        """Test planning with conversation history"""
        with patch.object(mock_orchestrator, '_execute_fallback_chain', new_callable=AsyncMock) as mock_chain:
            mock_chain.return_value = {
                'status': 'completed',
                'actions': []
            }
            
            history = [
                {'role': 'user', 'content': 'Previous message'},
                {'role': 'assistant', 'content': 'Previous response'}
            ]
            
            result = await mock_orchestrator.plan(
                instruction="Continue task",
                context={},
                conversation_history=history
            )
            
            assert result is not None
            mock_chain.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_plan_all_providers_failed(self, mock_orchestrator):
        """Test when all providers fail"""
        with patch.object(mock_orchestrator, '_execute_fallback_chain', new_callable=AsyncMock) as mock_chain:
            mock_chain.return_value = None
            
            result = await mock_orchestrator.plan(
                instruction="Test instruction",
                context={}
            )
            
            assert result['status'] == 'failed'
            assert result['error']['code'] == 'ALL_PROVIDERS_FAILED'
            assert mock_orchestrator.stats['failed_requests'] == 1
    
    @pytest.mark.asyncio
    async def test_plan_exception_handling(self, mock_orchestrator):
        """Test exception handling in planning"""
        with patch.object(mock_orchestrator, '_execute_fallback_chain', new_callable=AsyncMock) as mock_chain:
            mock_chain.side_effect = Exception("Unexpected error")
            
            result = await mock_orchestrator.plan(
                instruction="Test instruction",
                context={}
            )
            
            assert result['status'] == 'failed'
            assert result['error']['code'] == 'PLANNING_ERROR'
            assert mock_orchestrator.stats['failed_requests'] == 1


class TestLLMOrchestratorComplexity:
    """Test complexity calculation"""
    
    @pytest.fixture
    def orchestrator(self):
        """Create basic orchestrator"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orch = LLMOrchestrator(config_path=temp_path)
            yield orch
        finally:
            os.unlink(temp_path)
    
    def test_calculate_complexity_simple(self, orchestrator):
        """Test complexity for simple instruction"""
        score = orchestrator._calculate_complexity("Write hello in A1")
        assert isinstance(score, (int, float))
        assert score >= 0
    
    def test_calculate_complexity_medium(self, orchestrator):
        """Test complexity for medium instruction"""
        score = orchestrator._calculate_complexity(
            "Create a chart with data from A1:B10 and sort by column A"
        )
        assert isinstance(score, (int, float))
        assert score > 0
    
    def test_calculate_complexity_high(self, orchestrator):
        """Test complexity for complex instruction"""
        score = orchestrator._calculate_complexity(
            "Create pivot table, apply conditional formatting, insert chart with trendline, and export to PDF"
        )
        assert isinstance(score, (int, float))
        assert score > 0


class TestLLMOrchestratorFallbackChain:
    """Test fallback chain execution"""
    
    @pytest.fixture
    def orchestrator_with_chain(self):
        """Create orchestrator with fallback chain"""
        config_data = {
            'gemini': {'enabled': True},
            'openai': {'enabled': True},
            'fallback_chain': {
                'chain': [
                    {
                        'provider': 'gemini',
                        'model': 'flash',
                        'timeout': 5,
                        'trigger_on_failure': False
                    },
                    {
                        'provider': 'openai',
                        'model': 'mini',
                        'timeout': 5,
                        'trigger_on_failure': True
                    }
                ]
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient'), \
                 patch('agent.llm.llm_orchestrator.OpenAIClient'):
                orch = LLMOrchestrator(config_path=temp_path)
                orch.parser = Mock()
                orch.parser.parse = Mock(return_value={'status': 'completed', 'actions': []})
                yield orch
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_fallback_chain_first_success(self, orchestrator_with_chain):
        """Test fallback chain when first provider succeeds"""
        with patch.object(orchestrator_with_chain, '_call_provider', new_callable=AsyncMock) as mock_call:
            mock_call.return_value = {
                'response': '{"actions": []}',
                'model_used': 'gemini:flash',
                'tokens': {'total': 50}
            }
            
            result = await orchestrator_with_chain._execute_fallback_chain(
                messages=[{'role': 'user', 'content': 'test'}],
                complexity_score=0.5,
                instruction="test",
                context={}
            )
            
            assert result is not None
            assert result['model_used'] == 'gemini:flash'
            mock_call.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_fallback_chain_timeout(self, orchestrator_with_chain):
        """Test fallback chain timeout handling"""
        async def slow_call(*args, **kwargs):
            await asyncio.sleep(10)
            return None
        
        with patch.object(orchestrator_with_chain, '_call_provider', new_callable=AsyncMock) as mock_call:
            mock_call.side_effect = slow_call
            
            result = await orchestrator_with_chain._execute_fallback_chain(
                messages=[],
                complexity_score=0.5,
                instruction="test",
                context={}
            )
            
            # Should timeout and return None
            assert result is None


class TestLLMOrchestratorStats:
    """Test statistics tracking"""
    
    def test_stats_initialization(self):
        """Test stats are properly initialized"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            
            assert orchestrator.stats['total_requests'] == 0
            assert orchestrator.stats['successful_requests'] == 0
            assert orchestrator.stats['failed_requests'] == 0
            assert orchestrator.stats['fallback_count'] == 0
            assert orchestrator.stats['total_tokens'] == 0
        finally:
            os.unlink(temp_path)
    
    def test_get_stats(self):
        """Test getting statistics"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            stats = orchestrator.get_stats()
            
            assert isinstance(stats, dict)
            assert 'total_requests' in stats
            assert 'success_rate' in stats
        finally:
            os.unlink(temp_path)
    
    def test_reset_stats(self):
        """Test resetting statistics"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            orchestrator.stats['total_requests'] = 100
            
            orchestrator.reset_stats()
            
            assert orchestrator.stats['total_requests'] == 0
        finally:
            os.unlink(temp_path)
    
    def test_get_stats_with_gemini_client(self):
        """Test get_stats when gemini client exists"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': True},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_client = Mock()
                mock_client.enabled = True
                mock_client.get_stats.return_value = {'requests': 10}
                mock_gemini.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                stats = orchestrator.get_stats()
                
                assert 'providers' in stats
                assert 'gemini' in stats['providers']
                assert stats['providers']['gemini']['requests'] == 10
        finally:
            os.unlink(temp_path)
    
    def test_get_stats_with_openai_client(self):
        """Test get_stats when openai client exists"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'api_key': 'test_key', 'enabled': True},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.OpenAIClient') as mock_openai:
                mock_client = Mock()
                mock_client.enabled = True
                mock_client.get_stats.return_value = {'requests': 5}
                mock_openai.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                stats = orchestrator.get_stats()
                
                assert 'providers' in stats
                assert 'openai' in stats['providers']
                assert stats['providers']['openai']['requests'] == 5
        finally:
            os.unlink(temp_path)
    
    def test_reset_stats_with_all_clients(self):
        """Test reset_stats when both clients exist"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': True},
            'openai': {'api_key': 'test_key', 'enabled': True},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini, \
                 patch('agent.llm.llm_orchestrator.OpenAIClient') as mock_openai:
                
                mock_gemini_client = Mock()
                mock_gemini_client.enabled = True
                mock_gemini_client.reset_stats = Mock()
                mock_gemini.return_value = mock_gemini_client
                
                mock_openai_client = Mock()
                mock_openai_client.enabled = True
                mock_openai_client.reset_stats = Mock()
                mock_openai.return_value = mock_openai_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                orchestrator.reset_stats()
                
                mock_gemini_client.reset_stats.assert_called_once()
                mock_openai_client.reset_stats.assert_called_once()
        finally:
            os.unlink(temp_path)


class TestLLMOrchestratorComplexityEdgeCases:
    """Test complexity calculation edge cases"""
    
    def test_calculate_complexity_disabled(self):
        """Test complexity when detection is disabled"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'complexity_detection': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            score = orchestrator._calculate_complexity("any instruction")
            
            assert score == 0.5  # Default medium complexity
        finally:
            os.unlink(temp_path)


class TestLLMOrchestratorConditionEvaluation:
    """Test condition evaluation logic"""
    
    def test_eval_condition_true(self):
        """Test evaluating condition that's true"""
        config_data = {
            'gemini': {'enabled': True},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_client = Mock()
                mock_client.enabled = False
                mock_gemini.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                result = orchestrator._eval_condition("gemini.enabled == true")
                
                assert result is True
        finally:
            os.unlink(temp_path)
    
    def test_eval_condition_false(self):
        """Test evaluating condition that's false"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            result = orchestrator._eval_condition("gemini.enabled == true")
            
            # Should return True because gemini.enabled is False, and we're checking == true
            # Actually the logic checks if the value IS True, so it should return False
            assert result is False
        finally:
            os.unlink(temp_path)
    
    def test_eval_condition_string_value(self):
        """Test evaluating condition with string value"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'test_key': 'test_value',
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            result = orchestrator._eval_condition("test_key == test_value")
            
            assert result is True
        finally:
            os.unlink(temp_path)
    
    def test_eval_condition_no_equals(self):
        """Test evaluating condition without == operator"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            result = orchestrator._eval_condition("some_condition")
            
            assert result is True  # Returns True for non-== conditions
        finally:
            os.unlink(temp_path)
    
    def test_eval_condition_exception(self):
        """Test evaluating condition that raises exception"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            result = orchestrator._eval_condition("invalid.nested.key == value")
            
            assert result is False  # Returns False on exception
        finally:
            os.unlink(temp_path)
    
    def test_eval_condition_false_value(self):
        """Test evaluating condition with false value"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            result = orchestrator._eval_condition("openai.enabled == false")
            
            assert result is True  # openai.enabled IS false
        finally:
            os.unlink(temp_path)
    
    def test_eval_condition_exception_during_navigation(self):
        """Test exception during config navigation (tests lines 338-340)"""
        config_data = {
            'gemini': {'enabled': True},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            
            # Create a mock config that raises exception on get()
            class ConfigWithException(dict):
                def get(self, key, default=None):
                    raise ValueError("Simulated config error")
            
            orchestrator.config = ConfigWithException(orchestrator.config)
            
            # This should catch exception and return False
            result = orchestrator._eval_condition("gemini.enabled == true")
            assert result is False
        finally:
            os.unlink(temp_path)


class TestLLMOrchestratorCallProvider:
    """Test _call_provider method with different providers"""
    
    @pytest.mark.asyncio
    async def test_call_provider_openai_enabled(self):
        """Test calling OpenAI provider when enabled"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'api_key': 'test_key', 'enabled': True},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.OpenAIClient') as mock_openai:
                mock_client = Mock()
                mock_client.enabled = True
                mock_client.generate_with_escalation = AsyncMock(return_value={
                    'response': 'test response',
                    'model_used': 'gpt-4o-mini'
                })
                mock_openai.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                messages = [{'role': 'user', 'content': 'test'}]
                
                result = await orchestrator._call_provider(
                    'openai', 'mini', messages, 0.5, 0
                )
                
                assert result is not None
                assert result['model_used'] == 'gpt-4o-mini'
                mock_client.generate_with_escalation.assert_called_once()
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_call_provider_anthropic_not_implemented(self):
        """Test calling Anthropic provider (not implemented)"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            messages = [{'role': 'user', 'content': 'test'}]
            
            result = await orchestrator._call_provider(
                'anthropic', 'sonnet', messages, 0.5, 0
            )
            
            assert result is None  # Anthropic not implemented
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_call_provider_unavailable(self):
        """Test calling provider that's not available"""
        config_data = {
            'gemini': {'enabled': False},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            orchestrator = LLMOrchestrator(config_path=temp_path)
            messages = [{'role': 'user', 'content': 'test'}]
            
            result = await orchestrator._call_provider(
                'gemini', 'flash', messages, 0.5, 0
            )
            
            assert result is None  # Gemini not enabled
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_call_provider_with_system_instruction(self):
        """Test calling provider with system instruction in messages"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': True},
            'openai': {'enabled': False},
            'fallback_chain': {'chain': []}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_client = Mock()
                mock_client.enabled = True
                mock_client.generate_with_escalation = AsyncMock(return_value={
                    'response': 'test response',
                    'model_used': 'gemini-flash'
                })
                mock_gemini.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                messages = [
                    {'role': 'system', 'content': 'You are a helpful assistant'},
                    {'role': 'user', 'content': 'test'}
                ]
                
                result = await orchestrator._call_provider(
                    'gemini', 'flash', messages, 0.5, 0
                )
                
                assert result is not None
                # Verify system instruction was extracted
                call_args = mock_client.generate_with_escalation.call_args
                assert call_args[1]['system_instruction'] == 'You are a helpful assistant'
        finally:
            os.unlink(temp_path)


class TestLLMOrchestratorFallbackChainAdvanced:
    """Test advanced fallback chain scenarios"""
    
    @pytest.mark.asyncio
    async def test_fallback_chain_general_exception(self):
        """Test fallback chain with general exception (non-timeout)"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': True},
            'openai': {'enabled': False},
            'fallback_chain': {
                'chain': [
                    {'provider': 'gemini', 'model': 'flash', 'timeout': 10},
                    {'provider': 'gemini', 'model': 'pro', 'timeout': 10}
                ]
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_client = Mock()
                mock_client.enabled = True
                # First call raises exception, second succeeds
                mock_client.generate_with_escalation = AsyncMock(
                    side_effect=[
                        ValueError("API Error"),
                        {'response': '{"actions": [{"id": "action_1", "name": "ReadRange", "args": {"range": "A1"}}]}', 'model_used': 'gemini-pro'}
                    ]
                )
                mock_gemini.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                messages = [{'role': 'user', 'content': 'test'}]
                
                result = await orchestrator._execute_fallback_chain(
                    messages, 0.5, "test instruction", {"sheet_data": []}
                )
                
                assert result is not None
                assert 'actions' in result
                assert orchestrator.stats['fallback_count'] == 1
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_fallback_chain_trigger_on_failure(self):
        """Test fallback chain with trigger_on_failure"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': True},
            'openai': {'enabled': False},
            'fallback_chain': {
                'chain': [
                    {'provider': 'gemini', 'model': 'flash', 'timeout': 10},
                    {'provider': 'gemini', 'model': 'pro', 'timeout': 10, 'trigger_on_failure': True}
                ]
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_client = Mock()
                mock_client.enabled = True
                mock_client.generate_with_escalation = AsyncMock(
                    return_value={'response': '{"actions": [{"id": "action_1", "name": "ReadRange", "args": {"range": "A1"}}]}', 'model_used': 'gemini-flash'}
                )
                mock_gemini.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                messages = [{'role': 'user', 'content': 'test'}]
                
                # First call should succeed, so second step with trigger_on_failure should be skipped
                result = await orchestrator._execute_fallback_chain(
                    messages, 0.5, "test instruction", {"sheet_data": []}
                )
                
                assert result is not None
                # Only one call should have been made (the first one)
                assert mock_client.generate_with_escalation.call_count == 1
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_fallback_chain_enabled_if_condition(self):
        """Test fallback chain with enabled_if condition"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': True},
            'openai': {'api_key': 'test_key', 'enabled': False},
            'fallback_chain': {
                'chain': [
                    {'provider': 'gemini', 'model': 'flash', 'timeout': 10},
                    {'provider': 'openai', 'model': 'mini', 'timeout': 10, 'enabled_if': 'openai.enabled == true'}
                ]
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_gemini_client = Mock()
                mock_gemini_client.enabled = True
                mock_gemini_client.generate_with_escalation = AsyncMock(
                    return_value={'response': '{"actions": [{"id": "action_1", "name": "ReadRange", "args": {"range": "A1"}}]}', 'model_used': 'gemini-flash'}
                )
                mock_gemini.return_value = mock_gemini_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                messages = [{'role': 'user', 'content': 'test'}]
                
                result = await orchestrator._execute_fallback_chain(
                    messages, 0.5, "test instruction", {"sheet_data": []}
                )
                
                assert result is not None
                # Second step should be skipped due to enabled_if condition not met
                assert mock_gemini_client.generate_with_escalation.call_count == 1
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_fallback_chain_skip_trigger_on_failure_no_failures(self):
        """Test fallback chain skips step with trigger_on_failure when no failures yet"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': True},
            'openai': {'enabled': False},
            'fallback_chain': {
                'chain': [
                    {'provider': 'gemini', 'model': 'flash', 'timeout': 10, 'trigger_on_failure': True},
                    {'provider': 'gemini', 'model': 'pro', 'timeout': 10}
                ]
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.GeminiClient') as mock_gemini:
                mock_client = Mock()
                mock_client.enabled = True
                mock_client.generate_with_escalation = AsyncMock(
                    return_value={'response': '{"actions": [{"id": "action_1", "name": "ReadRange", "args": {"range": "A1"}}]}', 'model_used': 'gemini-pro'}
                )
                mock_gemini.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                messages = [{'role': 'user', 'content': 'test'}]
                
                result = await orchestrator._execute_fallback_chain(
                    messages, 0.5, "test instruction", {"sheet_data": []}
                )
                
                assert result is not None
                # First step should be skipped, second should execute
                assert mock_client.generate_with_escalation.call_count == 1
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_fallback_chain_enabled_if_false_logs_skip(self):
        """Test fallback chain logs skip when enabled_if condition is false"""
        config_data = {
            'gemini': {'api_key': 'test_key', 'enabled': False},
            'openai': {'api_key': 'test_key', 'enabled': True},
            'fallback_chain': {
                'chain': [
                    {'provider': 'gemini', 'model': 'flash', 'timeout': 10, 'enabled_if': 'gemini.enabled == true'},
                    {'provider': 'openai', 'model': 'mini', 'timeout': 10}
                ]
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_path = f.name
        
        try:
            with patch('agent.llm.llm_orchestrator.OpenAIClient') as mock_openai:
                mock_client = Mock()
                mock_client.enabled = True
                mock_client.generate_with_escalation = AsyncMock(
                    return_value={'response': '{"actions": [{"id": "action_1", "name": "ReadRange", "args": {"range": "A1"}}]}', 'model_used': 'gpt-4o-mini'}
                )
                mock_openai.return_value = mock_client
                
                orchestrator = LLMOrchestrator(config_path=temp_path)
                messages = [{'role': 'user', 'content': 'test'}]
                
                # This should log skip for gemini and execute openai
                result = await orchestrator._execute_fallback_chain(
                    messages, 0.5, "test instruction", {"sheet_data": []}
                )
                
                assert result is not None
                # Only OpenAI should have been called
                assert mock_client.generate_with_escalation.call_count == 1
        finally:
            os.unlink(temp_path)