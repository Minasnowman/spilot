"""
Configuration module for Professional Writing Team MVP.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any


def load_agent_config() -> Dict[str, Any]:
    """
    Load agent configuration from JSON file.
    
    Returns:
        Dict containing agent configurations.
    """
    config_path = Path(__file__).parent / "agent_config.json"
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_workflow_config() -> Dict[str, Any]:
    """
    Load workflow configuration from JSON file.
    
    Returns:
        Dict containing workflow configurations.
    """
    config_path = Path(__file__).parent / "workflow_config.json"
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def validate_config() -> bool:
    """
    Validate all configuration files.
    
    Returns:
        bool: True if all configurations are valid, False otherwise.
    """
    try:
        # Validate agent config
        agent_config = load_agent_config()
        required_agents = ["assistant", "writer", "critic", "qa"]
        for agent in required_agents:
            if agent not in agent_config:
                print(f"Error: Missing configuration for agent: {agent}")
                return False
            
            required_fields = ["name", "description", "system_message_template"]
            for field in required_fields:
                if field not in agent_config[agent]:
                    print(f"Error: Missing field '{field}' in {agent} configuration")
                    return False
        
        # Validate workflow config
        workflow_config = load_workflow_config()
        required_sections = ["workflow", "handoffs", "context_variables", "rag"]
        for section in required_sections:
            if section not in workflow_config:
                print(f"Error: Missing section '{section}' in workflow configuration")
                return False
        
        print("✓ All configuration files are valid")
        return True
        
    except FileNotFoundError as e:
        print(f"Error: Configuration file not found: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in configuration file: {e}")
        return False
    except Exception as e:
        print(f"Error validating configuration: {e}")
        return False


__all__ = [
    'load_agent_config',
    'load_workflow_config',
    'validate_config',
]
