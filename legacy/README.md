# Legacy Files

This directory contains the original implementation files that have been refactored into the new package structure.

These files are kept for reference and can be removed once the migration is complete and tested.

## Files

- `say-what.py` - Original main CLI script (now `src/say_what/cli.py`)
- `nv.py` - NVIDIA client using OpenAI SDK (functionality moved to `src/say_what/providers/nvidia.py`)
- `nv2.py`, `nv3.py` - LiteLLM-based NVIDIA clients (can be recreated using the new provider system)

## Migration Status

The original functionality has been reorganized into:
- Proper Python package structure in `src/say_what/`
- Modular provider system
- Configuration management
- Improved error handling and logging