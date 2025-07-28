# Say-What

A command-line tool for interacting with Large Language Model (LLM) APIs from multiple providers in parallel.

## Features

- **Multi-provider support**: OpenAI, Anthropic, and NVIDIA APIs
- **Concurrent execution**: Call multiple providers simultaneously for comparison
- **Flexible configuration**: YAML configuration with environment variable support
- **JSON prompt files**: Structured prompt management with parameters
- **Retry logic**: Built-in retry mechanism with exponential backoff
- **Streaming support**: Real-time streaming responses (NVIDIA provider)

## Installation

### From Source

```bash
git clone <repository-url>
cd say-what
pip install -e .
```

### Development Installation

```bash
git clone <repository-url>
cd say-what
pip install -e ".[dev]"
```

## Quick Start

1. **Set up configuration**:
   ```bash
   cp config/config.yaml.example config/config.yaml
   # Edit config/config.yaml with your API keys
   ```

2. **Set environment variables** (recommended):
   ```bash
   export OPENAI_API_KEY="your-openai-key"
   export ANTHROPIC_API_KEY="your-anthropic-key"
   export NVIDIA_API_KEY="your-nvidia-key"
   ```

3. **Run with example prompt**:
   ```bash
   say-what --provider openai anthropic --prompt-file hello-world.json --config config/config.yaml
   ```

## Usage

### Basic Usage

```bash
say-what --provider <provider1> <provider2> --prompt-file <prompt.json> --config <config.yaml>
```

### Examples

```bash
# Single provider
say-what --provider openai --prompt-file prompts/examples/ai-joke.json --config config/config.yaml

# Multiple providers for comparison
say-what --provider openai anthropic nvidia --prompt-file prompts/examples/hello-world.json --config config/config.yaml

# Custom output file
say-what --provider nvidia --prompt-file prompts/examples/ai-joke.json --output my-response.json --config config/config.yaml
```

## Configuration

### Config File Structure

```yaml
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
  max_tokens: 4096
  temperature: 0.5
  role: system
  prompt_directory: ./prompts/examples
```

### Prompt File Structure

```json
{
    "prompt": "Tell me a joke about AI",
    "max_tokens": 150,
    "temperature": 0.7,
    "role": "system"
}
```

## Project Structure

```
say-what/
├── src/say_what/           # Main package
│   ├── cli.py             # CLI interface
│   ├── providers/         # Provider implementations
│   ├── config/           # Configuration management
│   └── utils/            # Utilities
├── config/               # Configuration files
├── prompts/examples/     # Example prompt files
├── tests/               # Test files
├── pyproject.toml       # Project configuration
└── requirements.txt     # Dependencies
```

## Development

### Setup Development Environment

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/

# Run tests
pytest
```

## API Providers

### Supported Providers

- **OpenAI**: GPT models via OpenAI API
- **Anthropic**: Claude models via Anthropic API  
- **NVIDIA**: Various models via NVIDIA NIM API

### Adding New Providers

1. Create a new provider class in `src/say_what/providers/`
2. Inherit from `BaseProvider`
3. Implement required methods
4. Register in `cli.py`

## Output

Responses are saved to files named `output.<provider>` by default, or to a custom file specified with `--output`.

Each output file contains the JSON response from the respective provider.

## License

MIT License - see LICENSE file for details.