#!/usr/bin/env python3
"""

This script sends a prompt (read from a JSON file) to the OpenAI client
and streams back the completion. By default, the output is written to
stdout, but can be redirected to a file. The API key can be specified
directly on the command line, or read from a file.

This script assumes the provider is NVIDIA and that the API used is the OpenAI API (V1).

"""

import sys
import json
import argparse
import os
#from openai import OpenAI
from litellm import completion

def setup_parser():

    # Set up argument parsing
    parser = argparse.ArgumentParser(
        description="Send a prompt to OpenAI and stream the response."
    )
    # Positional argument: JSON file containing the prompt
    parser.add_argument("prompt_file", help="JSON file containing the 'prompt' key.")

    # Optional argument: API key inline
    parser.add_argument( "-a", "--api_key", 
        help="API key for OpenAI (inline). Overrides key file if provided."
    )

    # Optional argument: API key file
    default_api_key_file = "./api_key"
    parser.add_argument( "-k", "--keyfile",
        default=default_api_key_file,
        help=f"File containing the API key (default '{default_api_key_file}')."
    )

    # Optional argument: config file
    default_config_file = "./config.yaml"
    parser.add_argument( "-c", "--configfile",
        default=default_config_file,
        help=f"File containing the API key (default '{default_config_file}')."
    )
    
    # Optional argument: Output file
    parser.add_argument( "-o", "--output",
        help="Output file (default 'stdout')."
    )

    return parser

def get_api_key():
    # Determine API key source
    #    - If the user provided -k (--key) use that directly.
    #    - Otherwise, read from the file specified by --keyfile (default: 'api_key').
    if args.key:
        api_key = args.key.strip()
    else:
        # Read the API key from a file
        if not os.path.isfile(args.keyfile):
            print(f"Error: Key file '{args.keyfile}' not found.")
            sys.exit(1)

        with open(args.keyfile, 'r') as f:
            api_key = f.read().strip()


def main():
    args = setup_parser().parse_args()
    # Read the JSON prompt file
    try:
        with open(args.prompt_file, 'r') as prompt_f:
            data = json.load(prompt_f)
    except FileNotFoundError:
        print(f"Error: Prompt file '{args.prompt_file}' not found.")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Prompt file '{args.prompt_file}' is not valid JSON.")
        sys.exit(1)

    # Extract the prompt text from the JSON
    prompt = data.get("prompt", "")
    if not prompt:
        print("Error: No 'prompt' key found in JSON, or value is empty.")
        sys.exit(1)

    # Initialize the OpenAI client
    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=api_key
    )

    # Create the chat completion request
    completion = client.chat.completions.create(
        model="deepseek-ai/deepseek-r1-distill-qwen-32b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6,
        top_p=0.7,
        max_tokens=4096,
        stream=True
    )

    # Write output (either a file or stdout)
    output_stream = open(args.output, 'w') if args.output else sys.stdout

    # Stream the completion response in chunks
    try:
        for chunk in completion:
            delta_content = chunk.choices[0].delta.content
            if delta_content:
                output_stream.write(delta_content)
    finally:
        # If writing to a file, close it
        if args.output:
            output_stream.close()

if __name__ == "__main__":
    main()
