"""
Configuration management for Professional Writing Team MVP.
Loads environment variables and provides centralized configuration.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Centralized configuration management."""
    
    # Gemini API Keys
    GEMINI_API_KEY_ASSISTANT: str = os.getenv("GEMINI_API_KEY_ASSISTANT", "")
    GEMINI_API_KEY_WRITER: str = os.getenv("GEMINI_API_KEY_WRITER", "")
    GEMINI_API_KEY_CRITIC: str = os.getenv("GEMINI_API_KEY_CRITIC", "")
    GEMINI_API_KEY_QA: str = os.getenv("GEMINI_API_KEY_QA", "")
    
    # Model Configuration
    GEMINI_MODEL_ASSISTANT: str = os.getenv("GEMINI_MODEL_ASSISTANT", "gemini-1.5-pro")
    GEMINI_MODEL_WRITER: str = os.getenv("GEMINI_MODEL_WRITER", "gemini-2.0-flash-exp")
    GEMINI_MODEL_CRITIC: str = os.getenv("GEMINI_MODEL_CRITIC", "gemini-1.5-pro")
    GEMINI_MODEL_QA: str = os.getenv("GEMINI_MODEL_QA", "gemini-2.0-flash-exp")
    
    # Workflow Configuration
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "5"))
    TIMEOUT_SECONDS: int = int(os.getenv("TIMEOUT_SECONDS", "300"))
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate that all required configuration is present.
        
        Returns:
            bool: True if configuration is valid, False otherwise.
        """
        required_keys = [
            cls.GEMINI_API_KEY_ASSISTANT,
            cls.GEMINI_API_KEY_WRITER,
            cls.GEMINI_API_KEY_CRITIC,
            cls.GEMINI_API_KEY_QA,
        ]
        
        missing_keys = []
        for i, key in enumerate(required_keys, 1):
            if not key:
                agent_names = ["ASSISTANT", "WRITER", "CRITIC", "QA"]
                missing_keys.append(f"GEMINI_API_KEY_{agent_names[i-1]}")
        
        if missing_keys:
            print(f"Error: Missing required API keys: {', '.join(missing_keys)}")
            print("Please set them in your .env file or environment variables.")
            return False
        
        return True
    
    @classmethod
    def get_llm_config(cls, agent_type: str) -> dict:
        """
        Get LLM configuration for a specific agent type.
        
        Args:
            agent_type: Type of agent ("assistant", "writer", "critic", "qa")
            
        Returns:
            dict: LLM configuration dictionary for AutoGen
        """
        agent_configs = {
            "assistant": {
                "api_key": cls.GEMINI_API_KEY_ASSISTANT,
                "model": cls.GEMINI_MODEL_ASSISTANT,
            },
            "writer": {
                "api_key": cls.GEMINI_API_KEY_WRITER,
                "model": cls.GEMINI_MODEL_WRITER,
            },
            "critic": {
                "api_key": cls.GEMINI_API_KEY_CRITIC,
                "model": cls.GEMINI_MODEL_CRITIC,
            },
            "qa": {
                "api_key": cls.GEMINI_API_KEY_QA,
                "model": cls.GEMINI_MODEL_QA,
            },
        }
        
        config = agent_configs.get(agent_type.lower())
        if not config:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        return {
            "config_list": [
                {
                    "model": config["model"],
                    "api_key": config["api_key"],
                    "api_type": "google",
                }
            ],
            "temperature": 0.7,
            "timeout": cls.TIMEOUT_SECONDS,
        }


# Create a singleton instance
config = Config()
