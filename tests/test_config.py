"""Tests for configuration loading."""

import pytest
import tempfile
import os
import json
import yaml
from say_what.config.loader import load_config, load_prompt, expand_environment_variables


def test_load_config():
    """Test loading YAML configuration."""
    config_data = {
        'providers': {
            'openai': {
                'url': 'https://api.openai.com/v1/chat/completions',
                'api_key': '${OPENAI_API_KEY}'
            }
        },
        'defaults': {
            'max_tokens': 1000
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(config_data, f)
        config_path = f.name
    
    try:
        result = load_config(config_path)
        assert result == config_data
    finally:
        os.unlink(config_path)


def test_load_prompt():
    """Test loading JSON prompt file."""
    prompt_data = {
        'prompt': 'Test prompt',
        'max_tokens': 100,
        'temperature': 0.7
    }
    
    with tempfile.TemporaryDirectory() as temp_dir:
        prompt_file = os.path.join(temp_dir, 'test_prompt.json')
        with open(prompt_file, 'w') as f:
            json.dump(prompt_data, f)
        
        result = load_prompt('test_prompt.json', temp_dir)
        assert result == prompt_data


def test_expand_environment_variables():
    """Test environment variable expansion."""
    os.environ['TEST_VAR'] = 'test_value'
    
    config = {
        'api_key': '${TEST_VAR}',
        'static_value': 'unchanged',
        'nested': {
            'env_var': '${TEST_VAR}'
        }
    }
    
    result = expand_environment_variables(config)
    
    assert result['api_key'] == 'test_value'
    assert result['static_value'] == 'unchanged'
    assert result['nested']['env_var'] == 'test_value'
    
    # Clean up
    del os.environ['TEST_VAR']