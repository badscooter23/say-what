"""Main CLI interface for Say-What."""

import argparse
import json
import logging
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, List

from .config.loader import load_config, load_prompt, expand_environment_variables
from .providers.nvidia import NvidiaProvider
from .providers.openai_provider import OpenAIProvider, AnthropicProvider


def setup_logging():
    """Set up logging configuration."""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def get_provider_instance(provider_name: str, config: Dict[str, Any], api_key: str):
    """Get provider instance based on provider name."""
    provider_config = config.get('providers', {}).get(provider_name, {})
    api_url = provider_config.get('url')
    
    if not api_key or not api_url:
        raise ValueError(f"Missing API key or URL for provider {provider_name}")
    
    if provider_name == 'nvidia':
        return NvidiaProvider(api_key, api_url)
    elif provider_name == 'anthropic':
        return AnthropicProvider(api_key, api_url)
    elif provider_name == 'openai':
        return OpenAIProvider(api_key, api_url)
    else:
        # Default to OpenAI-compatible provider
        return OpenAIProvider(api_key, api_url)


def call_provider_api(provider_name: str, provider_instance, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Call a provider's API and return the result."""
    try:
        result = provider_instance.call_api(payload)
        return {provider_name: result}
    except Exception as e:
        logging.error(f"Error calling API for provider {provider_name}: {e}")
        return {provider_name: {'error': str(e)}}


def main():
    """Main CLI entry point."""
    setup_logging()

    parser = argparse.ArgumentParser(description="Say-What: LLM API Client")
    parser.add_argument('--provider', nargs='+', required=True, help='LLM provider name(s)')
    parser.add_argument('--api-key', help='API key for the provider')
    parser.add_argument('--prompt-file', required=True, help='Path to JSON prompt file')
    parser.add_argument('--output', help='Output file path (default: output.<provider>)')
    parser.add_argument('--config', help='Path to config YAML file')
    
    args = parser.parse_args()

    try:
        # Load configuration
        config = load_config(args.config)
        config = expand_environment_variables(config)
        
        # Load prompt
        prompt_directory = config.get('defaults', {}).get('prompt_directory', './prompts')
        prompt = load_prompt(args.prompt_file, prompt_directory)

        # Merge configuration
        payload = {**config.get('defaults', {}), **prompt}

        # Execute API calls concurrently
        with ThreadPoolExecutor() as executor:
            futures = []
            for provider in args.provider:
                provider_config = config.get('providers', {}).get(provider, {})
                api_key = args.api_key or provider_config.get('api_key') or os.getenv('API_KEY')
                
                try:
                    provider_instance = get_provider_instance(provider, config, api_key)
                    futures.append(
                        executor.submit(call_provider_api, provider, provider_instance, payload)
                    )
                except ValueError as e:
                    logging.error(str(e))
                    continue

            # Collect results and write outputs
            results = {}
            for future in as_completed(futures):
                result = future.result()
                results.update(result)
                
                for provider, response in result.items():
                    output_path = args.output if args.output else f"output.{provider}"
                    with open(output_path, 'w') as out_file:
                        out_file.write(json.dumps(response, indent=4))

        # Print results
        for provider, response in results.items():
            print(f"Response for {provider}: {json.dumps(response, indent=4)}")

    except Exception as e:
        logging.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()