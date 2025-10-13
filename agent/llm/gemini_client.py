"""
Gemini API Client - Google Generative AI integration
Clean, async-first, dengan retry logic dan error handling
"""

import os
import asyncio
from typing import Dict, List, Any, Optional
import google.generativeai as genai
from google.generativeai.types import GenerationConfig, HarmCategory, HarmBlockThreshold
import logging

logger = logging.getLogger(__name__)


class GeminiClient:
    """
    Async client untuk Google Gemini API
    Support Flash dan Pro models dengan auto-escalation
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Gemini client
        
        Args:
            config: Config dict dari llm_config.yaml
        """
        self.config = config
        self.api_key = os.getenv(config.get('api_key_env', 'GEMINI_API_KEY'))
        
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found in environment")
            self.enabled = False
            return
        
        genai.configure(api_key=self.api_key)
        self.enabled = True
        self.models = {}
        
        # Initialize models
        self._init_models()
        
        # Stats tracking
        self.stats = {
            'flash_calls': 0,
            'pro_calls': 0,
            'total_tokens': 0,
            'failures': 0,
            'escalations': 0
        }
    
    def _init_models(self):
        """Initialize Gemini models"""
        try:
            # Flash model
            flash_config = self.config['models']['flash']
            self.models['flash'] = {
                'model': genai.GenerativeModel(
                    model_name=flash_config['name'],
                    generation_config=self._get_generation_config(flash_config)
                ),
                'config': flash_config
            }
            
            # Pro model
            pro_config = self.config['models']['pro']
            self.models['pro'] = {
                'model': genai.GenerativeModel(
                    model_name=pro_config['name'],
                    generation_config=self._get_generation_config(pro_config)
                ),
                'config': pro_config
            }
            
            logger.info("Gemini models initialized: Flash and Pro")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini models: {e}")
            self.enabled = False
    
    def _get_generation_config(self, model_config: Dict) -> GenerationConfig:
        """
        Create GenerationConfig dari model config
        
        Args:
            model_config: Config untuk specific model
            
        Returns:
            GenerationConfig object
        """
        return GenerationConfig(
            max_output_tokens=model_config.get('max_tokens', 8192),
            temperature=model_config.get('temperature', 0.3),
            top_p=model_config.get('top_p', 0.95)
        )
    
    async def generate(
        self,
        prompt: str,
        model: str = 'flash',
        system_instruction: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate response dari Gemini
        
        Args:
            prompt: User prompt/instruction
            model: 'flash' atau 'pro'
            system_instruction: System instruction (optional)
            **kwargs: Additional params
            
        Returns:
            Dict dengan response, tokens, model_used
        """
        if not self.enabled:
            raise RuntimeError("Gemini client not enabled (API key missing)")
        
        if model not in self.models:
            raise ValueError(f"Invalid model: {model}. Use 'flash' or 'pro'")
        
        retry_config = self.config.get('retry', {})
        max_attempts = retry_config.get('max_attempts', 3)
        initial_delay = retry_config.get('initial_delay', 1)
        backoff = retry_config.get('backoff_multiplier', 2)
        
        for attempt in range(max_attempts):
            try:
                # Update stats
                if model == 'flash':
                    self.stats['flash_calls'] += 1
                else:
                    self.stats['pro_calls'] += 1
                
                # Build messages
                messages = []
                if system_instruction:
                    messages.append({"role": "user", "parts": [system_instruction]})
                    messages.append({"role": "model", "parts": ["Understood. I will follow these instructions."]})
                
                messages.append({"role": "user", "parts": [prompt]})
                
                # Call API
                model_obj = self.models[model]['model']
                
                # Generate content
                response = await asyncio.to_thread(
                    model_obj.generate_content,
                    prompt,
                    safety_settings={
                        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                    }
                )
                
                # Extract response
                if not response.text:
                    raise RuntimeError("Empty response from Gemini")
                
                # Calculate tokens (approximate)
                input_tokens = len(prompt.split()) * 1.3  # Rough estimate
                output_tokens = len(response.text.split()) * 1.3
                total_tokens = int(input_tokens + output_tokens)
                
                self.stats['total_tokens'] += total_tokens
                
                logger.info(f"Gemini {model} success: {total_tokens} tokens")
                
                return {
                    'response': response.text,
                    'model_used': f"gemini-{model}",
                    'tokens': {
                        'input': int(input_tokens),
                        'output': int(output_tokens),
                        'total': total_tokens
                    },
                    'finish_reason': 'stop'
                }
                
            except Exception as e:
                logger.warning(f"Gemini {model} attempt {attempt + 1}/{max_attempts} failed: {e}")
                self.stats['failures'] += 1
                
                if attempt < max_attempts - 1:
                    delay = initial_delay * (backoff ** attempt)
                    await asyncio.sleep(delay)
                else:
                    raise RuntimeError(f"Gemini {model} failed after {max_attempts} attempts: {e}")
    
    async def generate_with_escalation(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        complexity_score: float = 0.0,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate dengan auto-escalation Flash → Pro
        
        Args:
            prompt: User prompt
            system_instruction: System instruction
            complexity_score: Complexity score (0-1)
            **kwargs: Additional params
            
        Returns:
            Dict dengan response
        """
        # Check escalation triggers
        should_use_pro = self._should_escalate(prompt, complexity_score, kwargs.get('failure_count', 0))
        
        model = 'pro' if should_use_pro else 'flash'
        
        if should_use_pro:
            logger.info(f"Auto-escalating to Pro (complexity: {complexity_score})")
            self.stats['escalations'] += 1
        
        try:
            return await self.generate(prompt, model, system_instruction, **kwargs)
        except Exception as e:
            # Jika Flash gagal, coba Pro
            if model == 'flash':
                logger.warning(f"Flash failed, escalating to Pro: {e}")
                self.stats['escalations'] += 1
                return await self.generate(prompt, 'pro', system_instruction, **kwargs)
            else:
                raise
    
    def _should_escalate(self, prompt: str, complexity_score: float, failure_count: int) -> bool:
        """
        Determine apakah perlu escalate ke Pro
        
        Args:
            prompt: User prompt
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
            
            # Check instruction length
            if 'instruction_length' in condition:
                threshold = int(condition.split('>')[1].strip())
                if len(prompt) > threshold:
                    logger.info(f"Escalation trigger: {trigger.get('reason')}")
                    return True
            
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
            
            # Check ambiguous keywords
            if 'ambiguous_keywords' in condition:
                keywords = trigger.get('keywords', [])
                if any(kw.lower() in prompt.lower() for kw in keywords):
                    logger.info(f"Escalation trigger: {trigger.get('reason')}")
                    return True
        
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get usage statistics"""
        return {
            **self.stats,
            'enabled': self.enabled,
            'flash_available': 'flash' in self.models,
            'pro_available': 'pro' in self.models
        }
    
    def reset_stats(self):
        """Reset statistics"""
        self.stats = {
            'flash_calls': 0,
            'pro_calls': 0,
            'total_tokens': 0,
            'failures': 0,
            'escalations': 0
        }