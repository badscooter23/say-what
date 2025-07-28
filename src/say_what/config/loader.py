"""Configuration loading utilities."""

import json
import yaml
import os
from typing import Dict, Any


def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from YAML file."""
    if not config_path or not os.path.exists(config_path):
        return {}
    
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)


def load_prompt(prompt_path: str, prompt_directory: str = "./prompts") -> Dict[str, Any]:
    """Load prompt from JSON file."""
    full_path = os.path.join(prompt_directory, prompt_path)
    
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"Prompt file not found: {full_path}")
    
    with open(full_path, 'r') as file:
        return json.load(file)


def expand_environment_variables(config: Dict[str, Any]) -> Dict[str, Any]:
    """Expand environment variables in configuration values."""
    def expand_value(value):
        if isinstance(value, str) and value.startswith('${') and value.endswith('}'):
            env_var = value[2:-1]
            return os.getenv(env_var, value)
        elif isinstance(value, dict):
            return {k: expand_value(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [expand_value(v) for v in value]
        return value
    
    return expand_value(config)