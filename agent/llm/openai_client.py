"""
OpenAI API Client - Fallback provider
Support GPT-4o-mini dan GPT-4o dengan escalation
"""

import os
import asyncio
from typing import Dict, List, Any, Optional
from openai import AsyncOpenAI
import logging

logger = logging.getLogger(__name__)


class OpenAIClient:
    """
    Async client untuk OpenAI API
    Digunakan sebagai fallback dari Gemini
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize OpenAI client
        
        Args:
            config: Config dict dari llm_config.yaml
        """
        self.config = config
        self.api_key = os.getenv(config.get('api_key_env', 'OPENAI_API_KEY'))
        
        if not self.api_key:
            logger.warning("OPENAI_API_KEY not found in environment")
            self.enabled = False
            return
        
        self.client = AsyncOpenAI(api_key=self.api_key)
        self.enabled = True
        self.models = config.get('models', {})
        
        # Stats tracking
        self.stats = {
            'mini_calls': 0,
            'standard_calls': 0,
            'total_tokens': 0,
            'failures': 0,
            'escalations': 0
        }
        
        logger.info("OpenAI client initialized")
    
    async def generate(
        self,
        prompt: str,
        model: str = 'mini',
        system_instruction: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate response dari OpenAI
        
        Args:
            prompt: User prompt
            model: 'mini' atau 'standard'
            system_instruction: System instruction
            **kwargs: Additional params
            
        Returns:
            Dict dengan response, tokens, model_used
        """
        if not self.enabled:
            raise RuntimeError("OpenAI client not enabled (API key missing)")
        
        if model not in self.models:
            raise ValueError(f"Invalid model: {model}. Use 'mini' or 'standard'")
        
        model_config = self.models[model]
        retry_config = self.config.get('retry', {})
        
        max_attempts = retry_config.get('max_attempts', 2)
        initial_delay = retry_config.get('initial_delay', 1)
        backoff = retry_config.get('backoff_multiplier', 2)
        
        for attempt in range(max_attempts):
            try:
                # Update stats
                if model == 'mini':
                    self.stats['mini_calls'] += 1
                else:
                    self.stats['standard_calls'] += 1
                
                # Build messages
                messages = []
                if system_instruction:
                    messages.append({"role": "system", "content": system_instruction})
                
                messages.append({"role": "user", "content": prompt})
                
                # Call API
                response = await self.client.chat.completions.create(
                    model=model_config['name'],
                    messages=messages,
                    max_tokens=model_config.get('max_tokens', 4096),
                    temperature=model_config.get('temperature', 0.3),
                    top_p=model_config.get('top_p', 0.95)
                )
                
                # Extract response
                if not response.choices or not response.choices[0].message.content:
                    raise RuntimeError("Empty response from OpenAI")
                
                content = response.choices[0].message.content
                
                # Token usage
                usage = response.usage
                input_tokens = usage.prompt_tokens if usage else 0
                output_tokens = usage.completion_tokens if usage else 0
                total_tokens = usage.total_tokens if usage else 0
                
                self.stats['total_tokens'] += total_tokens
                
                logger.info(f"OpenAI {model} success: {total_tokens} tokens")
                
                return {
                    'response': content,
                    'model_used': f"openai-{model}",
                    'tokens': {
                        'input': input_tokens,
                        'output': output_tokens,
                        'total': total_tokens
                    },
                    'finish_reason': response.choices[0].finish_reason
                }
                
            except Exception as e:
                logger.warning(f"OpenAI {model} attempt {attempt + 1}/{max_attempts} failed: {e}")
                self.stats['failures'] += 1
                
                if attempt < max_attempts - 1:
                    delay = initial_delay * (backoff ** attempt)
                    await asyncio.sleep(delay)
                else:
                    raise RuntimeError(f"OpenAI {model} failed after {max_attempts} attempts: {e}")
    
    async def generate_with_escalation(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        complexity_score: float = 0.0,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate dengan auto-escalation mini → standard
        
        Args:
            prompt: User prompt
            system_instruction: System instruction
            complexity_score: Complexity score (0-1)
            **kwargs: Additional params
            
        Returns:
            Dict dengan response
        """
        # Check escalation
        should_use_standard = self._should_escalate(complexity_score, kwargs.get('failure_count', 0))
        
        model = 'standard' if should_use_standard else 'mini'
        
        if should_use_standard:
            logger.info(f"Auto-escalating to Standard (complexity: {complexity_score})")
            self.stats['escalations'] += 1
        
        try:
            return await self.generate(prompt, model, system_instruction, **kwargs)
        except Exception as e:
            # Jika mini gagal, coba standard
            if model == 'mini':
                logger.warning(f"Mini failed, escalating to Standard: {e}")
                self.stats['escalations'] += 1
                return await self.generate(prompt, 'standard', system_instruction, **kwargs)
            else:
                raise
    
    def _should_escalate(self, complexity_score: float, failure_count: int) -> bool:
        """
        Determine apakah perlu escalate ke standard
        
        Args:
            complexity_score: Complexity score (0-1)
            failure_count: Jumlah failure sebelumnya
            
        Returns:
            True jika perlu escalate
        """
        escalation_config = self.config.get('escalation', {})
        
        if not escalation_config.get('enabled', True):
            return False
        
        triggers = escalation_config.get('triggers', [])
        
        for trigger in triggers:
            condition = trigger.get('condition', '')
            
            # Check failure count
            if 'failure_count' in condition:
                threshold = int(condition.split('>=')[1].strip())
                if failure_count >= threshold:
                    logger.info(f"Escalation trigger: {trigger.get('reason')}")
                    return True
            
            # Check complexity score
            if 'complexity_score' in condition:
                threshold = float(condition.split('>')[1].strip())
                if complexity_score > threshold:
                    logger.info(f"Escalation trigger: {trigger.get('reason')}")
                    return True
        
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get usage statistics"""
        return {
            **self.stats,
            'enabled': self.enabled,
            'mini_available': 'mini' in self.models,
            'standard_available': 'standard' in self.models
        }
    
    def reset_stats(self):
        """Reset statistics"""
        self.stats = {
            'mini_calls': 0,
            'standard_calls': 0,
            'total_tokens': 0,
            'failures': 0,
            'escalations': 0
        }