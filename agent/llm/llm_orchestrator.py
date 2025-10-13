"""
LLM Orchestrator - Multi-provider orchestration dengan fallback chain
Gemini (Flash → Pro) → OpenAI (Mini → Standard) → Anthropic (optional)
"""

import asyncio
from typing import Dict, List, Any, Optional
import logging
import yaml
from pathlib import Path

from .gemini_client import GeminiClient
from .openai_client import OpenAIClient
from .prompt_templates import build_conversation_messages, translate_indonesian_keywords
from .response_parser import ResponseParser

logger = logging.getLogger(__name__)


class LLMOrchestrator:
    """
    Orchestrator untuk multi-provider LLM calls
    Handle escalation, fallback, retry logic
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize orchestrator
        
        Args:
            config_path: Path ke llm_config.yaml (optional)
        """
        # Load config
        if config_path is None:
            config_path = Path(__file__).parent.parent / 'config' / 'llm_config.yaml'
        
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # Initialize clients
        self.gemini_client = None
        self.openai_client = None
        self.anthropic_client = None  # TODO: Implement jika enabled
        
        if self.config.get('gemini', {}).get('enabled', False):
            try:
                self.gemini_client = GeminiClient(self.config['gemini'])
                logger.info("Gemini client initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini: {e}")
        
        if self.config.get('openai', {}).get('enabled', False):
            try:
                self.openai_client = OpenAIClient(self.config['openai'])
                logger.info("OpenAI client initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI: {e}")
        
        # Initialize parser
        self.parser = ResponseParser()
        
        # Stats
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'fallback_count': 0,
            'total_tokens': 0
        }
    
    async def plan(
        self,
        instruction: str,
        context: Dict[str, Any],
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Main planning method - orchestrate LLM calls dengan fallback
        
        Args:
            instruction: User's natural language instruction
            context: Spreadsheet context
            conversation_history: Previous conversation (optional)
            
        Returns:
            Dict dengan status, actions, atau clarification
        """
        self.stats['total_requests'] += 1
        
        try:
            # Translate Indonesian keywords
            instruction = translate_indonesian_keywords(instruction)
            
            # Calculate complexity score
            complexity_score = self._calculate_complexity(instruction)
            logger.info(f"Complexity score: {complexity_score:.2f}")
            
            # Build messages
            messages = build_conversation_messages(instruction, context, conversation_history)
            
            # Try fallback chain
            result = await self._execute_fallback_chain(
                messages,
                complexity_score,
                instruction,
                context
            )
            
            if result:
                self.stats['successful_requests'] += 1
                
                # Add tokens to stats
                if 'tokens' in result:
                    self.stats['total_tokens'] += result['tokens'].get('total', 0)
                
                return result
            
            # All providers failed
            self.stats['failed_requests'] += 1
            return {
                'status': 'failed',
                'error': {
                    'code': 'ALL_PROVIDERS_FAILED',
                    'message': 'All LLM providers failed to generate a plan',
                    'retryable': True
                }
            }
            
        except Exception as e:
            logger.error(f"Planning failed: {e}")
            self.stats['failed_requests'] += 1
            return {
                'status': 'failed',
                'error': {
                    'code': 'PLANNING_ERROR',
                    'message': str(e),
                    'retryable': False
                }
            }
    
    async def _execute_fallback_chain(
        self,
        messages: List[Dict],
        complexity_score: float,
        instruction: str,
        context: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Execute fallback chain dari config
        
        Args:
            messages: Conversation messages
            complexity_score: Complexity score
            instruction: Original instruction
            context: Spreadsheet context
            
        Returns:
            Parsed result or None
        """
        chain = self.config.get('fallback_chain', {}).get('chain', [])
        failure_count = 0
        
        for step in chain:
            provider = step.get('provider')
            model = step.get('model')
            timeout = step.get('timeout', 10)
            
            # Check if should skip
            if step.get('trigger_on_failure') and failure_count == 0:
                continue
            
            # Check enabled_if condition
            enabled_if = step.get('enabled_if')
            if enabled_if and not self._eval_condition(enabled_if):
                logger.info(f"Skipping {provider}:{model} (condition not met)")
                continue
            
            logger.info(f"Trying {provider}:{model}...")
            
            try:
                result = await asyncio.wait_for(
                    self._call_provider(provider, model, messages, complexity_score, failure_count),
                    timeout=timeout
                )
                
                if result:
                    # Parse response
                    parsed = self.parser.parse(result['response'])
                    
                    # Add metadata
                    parsed['model_used'] = result.get('model_used', f"{provider}:{model}")
                    parsed['tokens'] = result.get('tokens', {})
                    
                    logger.info(f"Success with {provider}:{model}")
                    return parsed
                
            except asyncio.TimeoutError:
                logger.warning(f"{provider}:{model} timeout after {timeout}s")
                failure_count += 1
                self.stats['fallback_count'] += 1
                
            except Exception as e:
                logger.warning(f"{provider}:{model} failed: {e}")
                failure_count += 1
                self.stats['fallback_count'] += 1
        
        return None
    
    async def _call_provider(
        self,
        provider: str,
        model: str,
        messages: List[Dict],
        complexity_score: float,
        failure_count: int
    ) -> Optional[Dict[str, Any]]:
        """
        Call specific provider
        
        Args:
            provider: Provider name (gemini, openai, anthropic)
            model: Model name (flash, pro, mini, standard, sonnet)
            messages: Conversation messages
            complexity_score: Complexity score
            failure_count: Number of previous failures
            
        Returns:
            Response dict or None
        """
        # Extract system instruction dan user prompt
        system_instruction = None
        user_prompt = messages[-1]['content']
        
        for msg in messages:
            if msg['role'] == 'system':
                system_instruction = msg['content']
                break
        
        if provider == 'gemini' and self.gemini_client and self.gemini_client.enabled:
            return await self.gemini_client.generate_with_escalation(
                user_prompt,
                system_instruction=system_instruction,
                complexity_score=complexity_score,
                failure_count=failure_count
            )
        
        elif provider == 'openai' and self.openai_client and self.openai_client.enabled:
            return await self.openai_client.generate_with_escalation(
                user_prompt,
                system_instruction=system_instruction,
                complexity_score=complexity_score,
                failure_count=failure_count
            )
        
        elif provider == 'anthropic':
            # TODO: Implement Anthropic client
            logger.warning("Anthropic client not implemented yet")
            return None
        
        else:
            logger.warning(f"Provider {provider} not available or not enabled")
            return None
    
    def _calculate_complexity(self, instruction: str) -> float:
        """
        Calculate complexity score (0-1) dari instruction
        
        Args:
            instruction: User instruction
            
        Returns:
            Complexity score between 0 and 1
        """
        complexity_config = self.config.get('complexity_detection', {})
        
        if not complexity_config.get('enabled', True):
            return 0.5  # Default medium complexity
        
        score = 0.0
        factors = []
        
        # 1. Length-based complexity
        length_threshold = complexity_config.get('length_threshold', 500)
        length_score = min(len(instruction) / length_threshold, 1.0)
        score += length_score * 0.3
        factors.append(f"length={length_score:.2f}")
        
        # 2. High complexity keywords
        high_keywords = complexity_config.get('high_complexity_keywords', [])
        keyword_matches = sum(1 for kw in high_keywords if kw.lower() in instruction.lower())
        keyword_score = min(keyword_matches / 3, 1.0)  # Normalize by 3 keywords
        score += keyword_score * 0.4
        factors.append(f"keywords={keyword_score:.2f}")
        
        # 3. Multi-step indicators
        multi_step_indicators = complexity_config.get('multi_step_indicators', [])
        multi_step_matches = sum(1 for ind in multi_step_indicators if ind.lower() in instruction.lower())
        multi_step_score = min(multi_step_matches / 2, 1.0)
        score += multi_step_score * 0.3
        factors.append(f"multi_step={multi_step_score:.2f}")
        
        logger.debug(f"Complexity factors: {', '.join(factors)}")
        
        return min(score, 1.0)
    
    def _eval_condition(self, condition: str) -> bool:
        """
        Evaluate simple condition (e.g., "anthropic.enabled == true")
        
        Args:
            condition: Condition string
            
        Returns:
            True if condition met
        """
        try:
            # Simple parser untuk "key == value"
            if '==' in condition:
                key, value = condition.split('==')
                key = key.strip()
                value = value.strip()
                
                # Navigate config
                keys = key.split('.')
                current = self.config
                for k in keys:
                    current = current.get(k, {})
                
                # Compare
                if value.lower() == 'true':
                    return current is True
                elif value.lower() == 'false':
                    return current is False
                else:
                    return str(current) == value
            
            return True
        except Exception as e:
            logger.warning(f"Failed to evaluate condition '{condition}': {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get orchestrator statistics"""
        # Calculate success rate
        total = self.stats.get('total_requests', 0)
        successful = self.stats.get('successful_requests', 0)
        success_rate = (successful / total * 100) if total > 0 else 0.0
        
        stats = {
            **self.stats,
            'success_rate': round(success_rate, 2),
            'providers': {}
        }
        
        if self.gemini_client:
            stats['providers']['gemini'] = self.gemini_client.get_stats()
        
        if self.openai_client:
            stats['providers']['openai'] = self.openai_client.get_stats()
        
        return stats
    
    def reset_stats(self):
        """Reset all statistics"""
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'fallback_count': 0,
            'total_tokens': 0
        }
        
        if self.gemini_client:
            self.gemini_client.reset_stats()
        
        if self.openai_client:
            self.openai_client.reset_stats()