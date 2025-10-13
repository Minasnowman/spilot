"""
Comprehensive tests for Gemini Client
Target: 95%+ coverage for gemini_client.py
"""

import pytest
import pytest_asyncio
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import sys
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.llm.gemini_client import GeminiClient


class TestGeminiClientInitialization:
    """Test Gemini client initialization"""
    
    def test_init_without_api_key(self):
        """Test initialization without API key"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {'flash': {}, 'pro': {}}
        }
        
        with patch.dict(os.environ, {}, clear=True):
            client = GeminiClient(config)
            
            assert client.enabled is False
            assert client.api_key is None
    
    def test_init_with_api_key(self):
        """Test successful initialization with API key"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {
                    'name': 'gemini-1.5-flash',
                    'temperature': 0.7,
                    'max_tokens': 1000
                },
                'pro': {
                    'name': 'gemini-1.5-pro',
                    'temperature': 0.5,
                    'max_tokens': 2000
                }
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_api_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                mock_genai.GenerativeModel = Mock()
                client = GeminiClient(config)
                
                assert client.enabled is True
                assert client.api_key == 'test_api_key'
                mock_genai.configure.assert_called_with(api_key='test_api_key')
    
    def test_init_models_success(self):
        """Test successful model initialization"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {
                    'name': 'gemini-1.5-flash',
                    'temperature': 0.7,
                    'max_tokens': 1000,
                    'top_p': 0.9
                },
                'pro': {
                    'name': 'gemini-1.5-pro',
                    'temperature': 0.5,
                    'max_tokens': 2000,
                    'top_p': 0.95
                }
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                mock_model = Mock()
                mock_genai.GenerativeModel = Mock(return_value=mock_model)
                
                client = GeminiClient(config)
                
                assert 'flash' in client.models
                assert 'pro' in client.models
                assert client.stats['flash_calls'] == 0
                assert client.stats['pro_calls'] == 0
    
    def test_init_models_failure(self):
        """Test model initialization failure handling"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                mock_genai.GenerativeModel.side_effect = Exception("Model init failed")
                
                client = GeminiClient(config)
                
                assert client.enabled is False


class TestGeminiClientGenerationConfig:
    """Test generation config building"""
    
    def test_get_generation_config_basic(self):
        """Test basic generation config"""
        from google.generativeai.types import GenerationConfig
        
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {
                    'name': 'gemini-1.5-flash',
                    'temperature': 0.7,
                    'max_tokens': 1000
                },
                'pro': {'name': 'gemini-1.5-pro'}
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai'):
                client = GeminiClient(config)
                
                gen_config = client._get_generation_config(config['models']['flash'])
                
                # Returns GenerationConfig object, not dict
                assert isinstance(gen_config, GenerationConfig)
                assert gen_config.temperature == 0.7
                assert gen_config.max_output_tokens == 1000
    
    def test_get_generation_config_with_all_params(self):
        """Test generation config with all parameters"""
        from google.generativeai.types import GenerationConfig
        
        model_config = {
            'name': 'gemini-1.5-pro',
            'temperature': 0.8,
            'max_tokens': 2000,
            'top_p': 0.95,
            'top_k': 40
        }
        
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {'pro': model_config, 'flash': {}}
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai'):
                client = GeminiClient(config)
                
                gen_config = client._get_generation_config(model_config)
                
                # Access as object attributes, not dict
                assert isinstance(gen_config, GenerationConfig)
                assert gen_config.temperature == 0.8
                assert gen_config.max_output_tokens == 2000
                assert gen_config.top_p == 0.95


class TestGeminiClientGenerate:
    """Test text generation"""
    
    @pytest.fixture
    def mock_client(self):
        """Create mocked Gemini client"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {
                    'name': 'gemini-1.5-flash',
                    'temperature': 0.7,
                    'max_tokens': 1000
                },
                'pro': {
                    'name': 'gemini-1.5-pro',
                    'temperature': 0.5,
                    'max_tokens': 2000
                }
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                mock_model = Mock()
                mock_genai.GenerativeModel = Mock(return_value=mock_model)
                
                client = GeminiClient(config)
                client.enabled = True
                
                # Mock the models
                client.models['flash']['model'] = mock_model
                client.models['pro']['model'] = mock_model
                
                return client
    
    @pytest.mark.asyncio
    async def test_generate_with_flash_success(self, mock_client):
        """Test successful generation with Flash model"""
        mock_response = Mock()
        mock_response.text = '{"actions": [{"name": "Write"}]}'
        
        # Mock generate_content (sync method called via asyncio.to_thread)
        mock_client.models['flash']['model'].generate_content = Mock(
            return_value=mock_response
        )
        
        # Implementation expects string prompt, not list
        prompt = "Create a chart"
        
        result = await mock_client.generate(prompt, model='flash')
        
        assert result is not None
        assert 'response' in result
        assert result['response'] == '{"actions": [{"name": "Write"}]}'
        assert 'tokens' in result
        assert mock_client.stats['flash_calls'] == 1
    
    @pytest.mark.asyncio
    async def test_generate_with_pro_success(self, mock_client):
        """Test successful generation with Pro model"""
        mock_response = Mock()
        mock_response.text = '{"actions": []}'
        
        mock_client.models['pro']['model'].generate_content = Mock(
            return_value=mock_response
        )
        
        prompt = "Complex task"
        
        result = await mock_client.generate(prompt, model='pro')
        
        assert result is not None
        # Actual format: 'gemini-pro', not 'gemini:pro'
        assert result['model_used'] == 'gemini-pro'
        assert mock_client.stats['pro_calls'] == 1
    
    @pytest.mark.asyncio
    async def test_generate_client_disabled(self, mock_client):
        """Test generation when client is disabled"""
        mock_client.enabled = False
        
        # Implementation raises RuntimeError when disabled
        with pytest.raises(RuntimeError, match="Gemini client not enabled"):
            await mock_client.generate("test", model='flash')
    
    @pytest.mark.asyncio
    async def test_generate_invalid_model(self, mock_client):
        """Test generation with invalid model"""
        # Implementation raises ValueError for invalid model
        with pytest.raises(ValueError, match="Invalid model"):
            await mock_client.generate("test", model='invalid_model')
    
    @pytest.mark.asyncio
    async def test_generate_api_error(self, mock_client):
        """Test generation with API error"""
        # Make generate_content fail with exception
        mock_client.models['flash']['model'].generate_content = Mock(
            side_effect=Exception("API Error")
        )
        
        # Implementation has retry logic (3 attempts), then raises RuntimeError
        with pytest.raises(RuntimeError, match="Gemini flash failed after 3 attempts"):
            await mock_client.generate("test", model='flash')
        
        # Should have recorded 3 failures (one per attempt)
        assert mock_client.stats['failures'] == 3
    
    @pytest.mark.asyncio
    async def test_generate_with_retry(self, mock_client):
        """Test generation with retry on failure"""
        # First call fails, second succeeds
        mock_response = Mock()
        mock_response.text = '{"actions": []}'
        
        # Mock to fail first time, succeed second time
        mock_client.models['flash']['model'].generate_content = Mock(
            side_effect=[Exception("Temp failure"), mock_response]
        )
        
        # Client has retry logic - should succeed on second attempt
        result = await mock_client.generate("test", model='flash')
        
        assert result is not None
        assert 'response' in result
        assert result['response'] == '{"actions": []}'
        # Should have 1 failure recorded (first attempt)
        assert mock_client.stats['failures'] == 1


class TestGeminiClientEscalation:
    """Test auto-escalation logic"""
    
    @pytest.fixture
    def client(self):
        """Create Gemini client with escalation config"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {
                    'name': 'gemini-1.5-flash',
                    'temperature': 0.7,
                    'max_tokens': 1000
                },
                'pro': {
                    'name': 'gemini-1.5-pro',
                    'temperature': 0.5,
                    'max_tokens': 2000
                }
            },
            'escalation': {
                'enabled': True,
                'triggers': [
                    {
                        'condition': 'instruction_length > 500',
                        'reason': 'Long instruction'
                    },
                    {
                        'condition': 'complexity_score > 0.7',
                        'reason': 'High complexity'
                    }
                ]
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                mock_model = Mock()
                mock_genai.GenerativeModel = Mock(return_value=mock_model)
                
                client = GeminiClient(config)
                client.enabled = True
                client.models['flash']['model'] = mock_model
                client.models['pro']['model'] = mock_model
                
                return client
    
    def test_should_escalate_long_prompt(self, client):
        """Test escalation for long prompts"""
        long_prompt = "a" * 600  # > 500 chars
        
        should_escalate = client._should_escalate(long_prompt, 0.0, 0)
        
        assert should_escalate is True
    
    def test_should_escalate_high_complexity(self, client):
        """Test escalation for high complexity score"""
        should_escalate = client._should_escalate("short", 0.8, 0)
        
        assert should_escalate is True
    
    def test_should_not_escalate_simple(self, client):
        """Test no escalation for simple prompts"""
        should_escalate = client._should_escalate("simple prompt", 0.3, 0)
        
        assert should_escalate is False


class TestGeminiClientStats:
    """Test statistics tracking"""
    
    def test_get_stats(self):
        """Test getting statistics"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai'):
                client = GeminiClient(config)
                
                stats = client.get_stats()
                
                assert isinstance(stats, dict)
                assert 'flash_calls' in stats
                assert 'pro_calls' in stats
                assert 'total_tokens' in stats
    
    def test_reset_stats(self):
        """Test resetting statistics"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai'):
                client = GeminiClient(config)
                
                # Modify stats
                client.stats['flash_calls'] = 10
                client.stats['failures'] = 5
                
                client.reset_stats()
                
                assert client.stats['flash_calls'] == 0
                assert client.stats['failures'] == 0


class TestGeminiClientSystemInstruction:
    """Test system instruction handling"""
    
    @pytest.mark.asyncio
    async def test_generate_with_system_instruction(self):
        """Test generate with system instruction (tests lines 138-139)"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash', 'temperature': 0.7},
                'pro': {'name': 'gemini-1.5-pro', 'temperature': 0.5}
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                # Mock GenerationConfig
                mock_genai.GenerationConfig = Mock(return_value={})
                
                # Mock model
                mock_model = Mock()
                mock_response = Mock()
                mock_response.text = "Test response"
                mock_model.generate_content.return_value = mock_response
                
                mock_genai.GenerativeModel.return_value = mock_model
                
                client = GeminiClient(config)
                
                # Generate with system instruction
                result = await client.generate(
                    prompt="Write hello",
                    model='flash',
                    system_instruction="You are a helpful assistant."
                )
                
                assert result is not None
                assert result['response'] == "Test response"
    
    @pytest.mark.asyncio
    async def test_generate_empty_response_error(self):
        """Test error handling for empty response (tests line 160)"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                # Mock GenerationConfig
                mock_genai.GenerationConfig = Mock(return_value={})
                
                # Mock model with empty response
                mock_model = Mock()
                mock_response = Mock()
                mock_response.text = ""  # Empty response
                mock_model.generate_content.return_value = mock_response
                
                mock_genai.GenerativeModel.return_value = mock_model
                
                client = GeminiClient(config)
                
                # Should raise RuntimeError for empty response
                with pytest.raises(RuntimeError, match="Empty response from Gemini"):
                    await client.generate(prompt="Test", model='flash')


class TestGeminiClientGenerateWithEscalation:
    """Test generate_with_escalation method"""
    
    @pytest.mark.asyncio
    async def test_generate_with_escalation_uses_pro(self):
        """Test escalation to Pro model (tests lines 212-218)"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            },
            'escalation': {
                'enabled': True,
                'triggers': [
                    {
                        'condition': 'instruction_length > 100',
                        'reason': 'Long instruction'
                    }
                ]
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                # Mock model
                mock_model = Mock()
                mock_response = Mock()
                mock_response.text = "Pro response"
                mock_model.generate_content.return_value = mock_response
                
                mock_genai.GenerativeModel.return_value = mock_model
                
                client = GeminiClient(config)
                
                # Long prompt should trigger escalation
                long_prompt = "a" * 150
                result = await client.generate_with_escalation(
                    prompt=long_prompt,
                    complexity_score=0.8
                )
                
                assert result is not None
                assert client.stats['escalations'] > 0
    
    @pytest.mark.asyncio
    async def test_generate_with_escalation_flash_fallback(self):
        """Test Flash failure fallback to Pro (tests lines 224-227)"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            },
            'escalation': {'enabled': True, 'triggers': []}
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                # Mock GenerationConfig
                mock_genai.GenerationConfig = Mock(return_value={})
                
                # Mock Flash to fail after retries, then Pro succeeds
                call_count = {'count': 0}
                
                def mock_generate(*args, **kwargs):
                    call_count['count'] += 1
                    # Flash fails 3 times (retries), then Pro succeeds
                    if call_count['count'] <= 3:
                        raise Exception("Flash failed")
                    else:
                        response = Mock()
                        response.text = "Pro response"
                        return response
                
                mock_model = Mock()
                mock_model.generate_content.side_effect = mock_generate
                mock_genai.GenerativeModel.return_value = mock_model
                
                client = GeminiClient(config)
                
                # Should fallback to Pro after Flash failure
                result = await client.generate_with_escalation(
                    prompt="Test prompt",
                    complexity_score=0.3
                )
                
                assert result is not None
                assert result['response'] == "Pro response"
                assert client.stats['escalations'] >= 1
    
    @pytest.mark.asyncio
    async def test_generate_with_escalation_disabled(self):
        """Test escalation disabled (tests line 246)"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            },
            'escalation': {
                'enabled': False  # Escalation disabled
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai') as mock_genai:
                mock_model = Mock()
                mock_response = Mock()
                mock_response.text = "Flash response"
                mock_model.generate_content.return_value = mock_response
                
                mock_genai.GenerativeModel.return_value = mock_model
                
                client = GeminiClient(config)
                
                # Even with high complexity, should use Flash
                result = await client.generate_with_escalation(
                    prompt="a" * 200,
                    complexity_score=0.9
                )
                
                assert result is not None
                assert client.stats['escalations'] == 0  # No escalation


class TestGeminiClientEscalationTriggers:
    """Test escalation trigger conditions"""
    
    def test_should_escalate_failure_count(self):
        """Test failure count trigger (tests lines 262-265)"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            },
            'escalation': {
                'enabled': True,
                'triggers': [
                    {
                        'condition': 'failure_count >= 2',
                        'reason': 'Multiple failures'
                    }
                ]
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai'):
                client = GeminiClient(config)
                
                # Should escalate with failure_count >= 2
                should_escalate = client._should_escalate(
                    prompt="test",
                    complexity_score=0.3,
                    failure_count=2
                )
                
                assert should_escalate is True
    
    def test_should_escalate_ambiguous_keywords(self):
        """Test ambiguous keywords trigger (tests lines 276-279)"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            },
            'escalation': {
                'enabled': True,
                'triggers': [
                    {
                        'condition': 'ambiguous_keywords',
                        'keywords': ['complex', 'analyze', 'detailed'],
                        'reason': 'Ambiguous request'
                    }
                ]
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai'):
                client = GeminiClient(config)
                
                # Should escalate with ambiguous keywords
                should_escalate = client._should_escalate(
                    prompt="Please analyze this complex data in detail",
                    complexity_score=0.3,
                    failure_count=0
                )
                
                assert should_escalate is True
    
    def test_should_not_escalate_no_keywords(self):
        """Test no escalation without keywords"""
        config = {
            'api_key_env': 'GEMINI_API_KEY',
            'models': {
                'flash': {'name': 'gemini-1.5-flash'},
                'pro': {'name': 'gemini-1.5-pro'}
            },
            'escalation': {
                'enabled': True,
                'triggers': [
                    {
                        'condition': 'ambiguous_keywords',
                        'keywords': ['complex', 'analyze'],
                        'reason': 'Ambiguous'
                    }
                ]
            }
        }
        
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            with patch('agent.llm.gemini_client.genai'):
                client = GeminiClient(config)
                
                # Should NOT escalate without keywords
                should_escalate = client._should_escalate(
                    prompt="Write hello world",
                    complexity_score=0.2,
                    failure_count=0
                )
                
                assert should_escalate is False