#!/usr/bin/env python3
"""
List Models Tool for Say-What

This script lists the available models for a given provider using the say-what configuration system.
It supports OpenAI, Anthropic, and NVIDIA providers.
"""

import argparse
import logging
import sys
from typing import Dict, Any, List

from src.say_what.config.loader import load_config, expand_environment_variables
from src.say_what.providers.nvidia import NvidiaProvider
from src.say_what.providers.openai_provider import OpenAIProvider, AnthropicProvider
from src.say_what.utils.http import create_session_with_retries


def setup_logging():
    """Set up logging configuration."""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def get_openai_models(api_key: str, base_url: str = "https://api.openai.com/v1") -> List[str]:
    """Get available models from OpenAI API."""
    session = create_session_with_retries()
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = session.get(f"{base_url}/models", headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [model['id'] for model in data.get('data', [])]
    except Exception as e:
        logging.error(f"Error fetching OpenAI models: {e}")
        return []


def get_anthropic_models(api_key: str) -> List[str]:
    """Get available models from Anthropic (static list for now)."""
    # Anthropic doesn't have a public models endpoint, so return known models
    return [
        "claude-3-5-sonnet-20241022",
        "claude-3-5-haiku-20241022", 
        "claude-3-opus-20240229",
        "claude-3-sonnet-20240229",
        "claude-3-haiku-20240307"
    ]


def get_nvidia_models(api_key: str, base_url: str = "https://integrate.api.nvidia.com/v1") -> List[str]:
    """Get available models from NVIDIA NIM API."""
    session = create_session_with_retries()
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = session.get(f"{base_url}/models", headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [model['id'] for model in data.get('data', [])]
    except Exception as e:
        logging.error(f"Error fetching NVIDIA models: {e}")
        return []


def list_models_for_provider(provider_name: str, config: Dict[str, Any]) -> List[str]:
    """List available models for a specific provider."""
    providers_config = config.get('providers', {})
    provider_config = providers_config.get(provider_name, {})
    
    if not provider_config:
        logging.error(f"Provider '{provider_name}' not found in configuration")
        return []
    
    api_key = provider_config.get('api_key')
    base_url = provider_config.get('url', '')
    
    if not api_key:
        logging.error(f"API key not found for provider '{provider_name}'")
        return []
    
    logging.info(f"Fetching models for provider: {provider_name}")
    
    if provider_name == 'openai':
        return get_openai_models(api_key, base_url)
    elif provider_name == 'anthropic':
        return get_anthropic_models(api_key)
    elif provider_name == 'nvidia':
        return get_nvidia_models(api_key, base_url)
    else:
        logging.error(f"Unsupported provider: {provider_name}")
        return []


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description='List available models for Say-What providers')
    parser.add_argument('--provider', required=True, 
                       choices=['openai', 'anthropic', 'nvidia', 'all'],
                       help='Provider to list models for')
    parser.add_argument('--config', default='config/config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    else:
        setup_logging()
    
    # Load and expand configuration
    config = load_config(args.config)
    if not config:
        logging.error(f"Failed to load configuration from {args.config}")
        sys.exit(1)
    
    config = expand_environment_variables(config)
    
    # List models for specified provider(s)
    if args.provider == 'all':
        providers = config.get('providers', {}).keys()
    else:
        providers = [args.provider]
    
    for provider in providers:
        print(f"\n=== {provider.upper()} Models ===")
        models = list_models_for_provider(provider, config)
        
        if models:
            for model in sorted(models):
                print(f"  {model}")
            print(f"\nTotal: {len(models)} models")
        else:
            print("  No models found or error occurred")


if __name__ == '__main__':
    main()