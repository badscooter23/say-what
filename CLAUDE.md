# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Say-What is a command-line LLM API client that enables parallel interaction with multiple Large Language Model providers. The tool reads prompts from JSON files, sends them to configured API providers concurrently, and outputs responses to provider-specific files.

## Core Architecture

### Main Components

- **say-what.py**: Primary CLI tool supporting multiple providers simultaneously with concurrent API calls using ThreadPoolExecutor
- **nv.py**: NVIDIA-specific client using OpenAI SDK for streaming responses  
- **nv2.py/nv3.py**: LiteLLM-based clients for NVIDIA NIM API with different models (deepseek-r1, llama3-70b)
- **config.yaml**: Provider configuration with URLs, API keys, and default parameters
- **prompts/**: Directory containing JSON prompt files with parameters

### Configuration System

The tool uses a dual configuration approach:
- **YAML config file** (`config.yaml`): Defines provider endpoints, API keys (with environment variable substitution), and global defaults
- **JSON prompt files**: Contain prompt text and request-specific parameters (max_tokens, temperature, role)

Configuration merging follows this precedence: CLI args > prompt file > config defaults

### API Integration Patterns

- **Concurrent execution**: Uses ThreadPoolExecutor to call multiple providers in parallel
- **Retry logic**: Built-in retry mechanism with exponential backoff for failed requests
- **Multiple API styles**: Supports both direct HTTP requests (main tool) and SDK-based clients (OpenAI, LiteLLM)
- **Streaming support**: NVIDIA clients support real-time streaming responses

## Common Commands

### Installation and Setup
```bash
# Install the package
pip install -e .

# Install for development
pip install -e ".[dev]"

# Set up configuration
cp config/config.yaml.example config/config.yaml
```

### Running the CLI tool
```bash
# Using the installed command
say-what --provider openai anthropic nvidia --prompt-file hello-world.json --config config/config.yaml

# Multiple providers for comparison
say-what --provider openai anthropic --prompt-file prompts/examples/ai-joke.json --config config/config.yaml
```

### Development Commands
```bash
# Run tests
pytest

# Format code
black src/ tests/

# Type checking
mypy src/

# Lint code
flake8 src/ tests/
```

## Key Files and Directories

- `src/say_what/`: Main package source code
- `config/config.yaml.example`: Configuration template
- `prompts/examples/`: Sample JSON prompt files
- `tests/`: Test suite
- `legacy/`: Original implementation files (for reference)
- `pyproject.toml`: Project configuration and dependencies
- `requirements.txt`: Core dependencies

## Development Notes

- The tool now uses proper Python packaging with src/ layout
- Modular provider system allows easy addition of new LLM providers
- Configuration supports environment variable substitution using `${VAR_NAME}` syntax
- Concurrent execution allows testing multiple providers simultaneously
- Comprehensive test coverage with pytest
- Code quality tools: black, flake8, mypy
- API keys should never be committed - use environment variables or local config files