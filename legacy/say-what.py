#!/usr/bin/env python3
"""
Say-What: LLM API Client

Description:
    Say-What is a command-line tool for interacting with Large Language Model (LLM) APIs from multiple providers in parallel.
    It reads a prompt and related parameters from a JSON file, uses the specified API providers to generate responses, and
    outputs the results to files named `output.<provider>` by default or a user-specified file.

Behavior:
    - Supports multiple providers simultaneously.
    - Retries failed or timed-out requests automatically.
    - Reads API configurations from a YAML config file.
    - Outputs responses to provider-specific files by default.

Usage:
    ./say-what.py --provider openai anthropic --api-key YOUR_API_KEY \
                  --prompt-file prompt.json --output response.txt \
                  --config config.yaml

Arguments:
    --provider       One or more LLM provider names (space-separated)
    --api-key        API key for the provider (can be overridden by config file)
    --prompt-file    Path to the JSON file containing the prompt and parameters
    --output         Optional path to output file (default: output.<provider>)
    --config         Optional path to a config YAML file containing provider details

Prompt File Format (prompt.json):
{
    "prompt": "Tell me a joke about AI",
    "max_tokens": 150,
    "temperature": 0.7,
    "role": "system"
}

Config File Format (config.yaml):
providers:
  openai:
    url: https://api.openai.com/v1/chat/completions
    api_key: ${OPENAI_API_KEY}
  anthropic:
    url: https://api.anthropic.com/v1/complete
    api_key: ${ANTHROPIC_API_KEY}
  nvidia:
    url: https://integrate.api.nvidia.com/v1
    api_key: ${NVIDIA_API_KEY}
defaults:
  max_tokens: 512
  temperature: 0.5
  prompt_directory: ./prompts

Example:
    ./say-what.py --provider openai anthropic nvidia --prompt-file prompt.json --config config.yaml

"""

import json
import yaml
import requests
import argparse
import os
import logging
import sys

from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry


def setup_logging():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def load_config(config_path):
    if not config_path:
        return {}
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)


def load_prompt(prompt_path, prompt_directory):
    full_path = os.path.join(prompt_directory, prompt_path)
    with open(full_path, 'r') as file:
        return json.load(file)


def create_session_with_retries():
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


def call_api(provider, api_key, url, payload):
    session = create_session_with_retries()
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    try:
        response = session.post(url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()
        return {provider: response.json()}
    except Exception as e:
        logging.error(f"Error calling API for provider {provider}: {e}")
        return {provider: {'error': str(e)}}

def nvidia(api_key, url):
    from openai import OpenAI

    client = OpenAI(
        base_url = "https://integrate.api.nvidia.com/v1",
        api_key = api_key
        )

    completion = client.chat.completions.create(
        model=url,
        messages=[{"role":"user","content":""}],
        temperature=0.6,
        top_p=0.7,
        max_tokens=4096,
        stream=True
        )

    for chunk in completion:
        if chunk.choices[0].delta.content is not None:
            print(chunk.choices[0].delta.content, end="")

def main():
    setup_logging()

    parser = argparse.ArgumentParser(description="Say-What: LLM API Client")
    parser.add_argument('--provider', nargs='+', required=True, help='LLM provider name(s)')
    parser.add_argument('--api-key', help='API key for the provider')
    parser.add_argument('--prompt-file', required=True, help='Path to JSON prompt file')
    parser.add_argument('--output', help='Output file path (default: output.<provider>)')
    parser.add_argument('--config', help='Path to config YAML file')
    
    args = parser.parse_args()

    config = load_config(args.config)
    prompt_directory = config.get('defaults', {}).get('prompt_directory', './prompts')
    prompt = load_prompt(args.prompt_file, prompt_directory)

    payload = {**config.get('defaults', {}), **prompt}

    print(f"------- payload -------")
    print(payload)
    print(f"------- payload -------")

    with ThreadPoolExecutor() as executor:
        futures = []
        for provider in args.provider:
            provider_config = config.get('providers', {}).get(provider, {})
            print(f"------- provider_config.get(api_key) -------")
            print(provider_config)
            print(f"------- provider_config.get(api_key) -------")

            api_key = args.api_key or provider_config.get('api_key') or os.getenv('API_KEY')
            print(f"------- api_key -------")
            print(api_key)
            print(f"------- api_key -------")
            api_url = provider_config.get('url')

            if not api_key or not api_url:
                logging.error(f"Missing API key or URL for provider {provider}")
                continue

            futures.append(executor.submit(call_api, provider, api_key, api_url, payload))

        results = {}
        for future in as_completed(futures):
            result = future.result()
            results.update(result)
            for provider, response in result.items():
                output_path = args.output if args.output else f"output.{provider}"
                with open(output_path, 'w') as out_file:
                    out_file.write(json.dumps(response, indent=4))

    for provider, response in results.items():
        print(f"Response for {provider}: {json.dumps(response, indent=4)}")


if __name__ == '__main__':
    main()
