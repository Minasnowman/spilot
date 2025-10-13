"""
Config Loader untuk SheetCopilot
Memuat konfigurasi dari YAML dengan validasi dan environment variables
"""

import yaml
import os
from typing import Dict, Any, Optional
import logging


def load_config(config_path: str = None) -> Dict[str, Any]:
    """
    Load konfigurasi dari file YAML
    
    Args:
        config_path: Path ke file config.yaml
        
    Returns:
        Dictionary konfigurasi
        
    Raises:
        FileNotFoundError: Jika file config tidak ditemukan
        yaml.YAMLError: Jika format YAML tidak valid
    """
    if config_path is None:
        # Default path
        current_dir = os.path.dirname(__file__)
        config_path = os.path.join(current_dir, 'config.yaml')
    
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file tidak ditemukan: {config_path}")
    
    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        
        # Load environment variables untuk API keys
        config = _load_environment_variables(config)
        
        # Validate config
        _validate_config(config)
        
        return config
        
    except yaml.YAMLError as e:
        raise yaml.YAMLError(f"Error parsing YAML config: {str(e)}")


def _load_environment_variables(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Load API keys dari environment variables
    
    Args:
        config: Dictionary konfigurasi
        
    Returns:
        Config dengan API keys dari environment
    """
    # Load OpenAI API keys
    openai_keys = os.getenv('OPENAI_API_KEYS', '')
    if openai_keys:
        keys_list = [key.strip() for key in openai_keys.split(',') if key.strip()]
        if 'Agent' in config:
            if 'ChatGPT_1' in config['Agent']:
                config['Agent']['ChatGPT_1']['api_keys'] = keys_list
            if 'ChatGPT_2' in config['Agent']:
                config['Agent']['ChatGPT_2']['api_keys'] = keys_list
    
    # Load Gemini API key
    gemini_key = os.getenv('GEMINI_API_KEY', '')
    if gemini_key and 'Agent' in config and 'Gemini' in config['Agent']:
        config['Agent']['Gemini']['api_key'] = gemini_key
    
    # Load Anthropic API key (untuk fallback)
    anthropic_key = os.getenv('ANTHROPIC_API_KEY', '')
    if anthropic_key:
        # Add to config if needed for fallback
        pass
    
    return config


def _validate_config(config: Dict[str, Any]) -> None:
    """
    Validasi konfigurasi dasar
    
    Args:
        config: Dictionary konfigurasi
        
    Raises:
        ValueError: Jika konfigurasi tidak valid
    """
    # Validate Agent section
    if 'Agent' not in config:
        raise ValueError("Section 'Agent' tidak ditemukan dalam config")
    
    agent_config = config['Agent']
    
    # Validate backend
    backend = agent_config.get('backend', 'plan_only')
    valid_backends = ['plan_only', 'google', 'excel']
    if backend not in valid_backends:
        raise ValueError(f"Backend '{backend}' tidak valid. Pilihan: {valid_backends}")
    
    # Validate LLM Strategy
    if 'LLM_Strategy' in config:
        llm_strategy = config['LLM_Strategy']
        primary = llm_strategy.get('primary', 'Gemini')
        
        # Check if primary LLM config exists
        if primary not in agent_config:
            logging.warning(f"Primary LLM '{primary}' tidak ditemukan dalam config Agent")
    
    # Validate API keys (warn if missing)
    if 'Gemini' in agent_config:
        gemini_config = agent_config['Gemini']
        if not gemini_config.get('api_key'):
            logging.warning("Gemini API key tidak ditemukan. Set environment variable GEMINI_API_KEY")
    
    if 'ChatGPT_1' in agent_config:
        chatgpt_config = agent_config['ChatGPT_1']
        if not chatgpt_config.get('api_keys'):
            logging.warning("OpenAI API keys tidak ditemukan. Set environment variable OPENAI_API_KEYS")


def get_backend_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract konfigurasi backend dari config utama
    
    Args:
        config: Dictionary konfigurasi lengkap
        
    Returns:
        Dictionary konfigurasi backend
    """
    agent_config = config.get('Agent', {})
    
    return {
        'backend': agent_config.get('backend', 'plan_only'),
        'api_backend': agent_config.get('API_backend', 'xw'),
        'app_backend': agent_config.get('APP_backend', 'excel')
    }


def get_llm_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract konfigurasi LLM dari config utama
    
    Args:
        config: Dictionary konfigurasi lengkap
        
    Returns:
        Dictionary konfigurasi LLM
    """
    agent_config = config.get('Agent', {})
    llm_strategy = config.get('LLM_Strategy', {})
    
    primary_llm = llm_strategy.get('primary', 'Gemini')
    
    result = {
        'primary': primary_llm,
        'fallback_order': llm_strategy.get('fallback_order', ['ChatGPT_1', 'ChatGPT_2']),
        'enable_fallback': llm_strategy.get('enable_fallback', True)
    }
    
    # Add primary LLM config
    if primary_llm in agent_config:
        result['primary_config'] = agent_config[primary_llm]
    
    # Add fallback configs
    result['fallback_configs'] = {}
    for fallback_name in result['fallback_order']:
        if fallback_name in agent_config:
            result['fallback_configs'][fallback_name] = agent_config[fallback_name]
    
    return result


# Convenience functions
def load_agent_config(config_path: str = None) -> Dict[str, Any]:
    """Load dan return hanya section Agent"""
    config = load_config(config_path)
    return config.get('Agent', {})


def load_backend_config(config_path: str = None) -> Dict[str, Any]:
    """Load dan return konfigurasi backend"""
    config = load_config(config_path)
    return get_backend_config(config)


def load_llm_config(config_path: str = None) -> Dict[str, Any]:
    """Load dan return konfigurasi LLM"""
    config = load_config(config_path)
    return get_llm_config(config)