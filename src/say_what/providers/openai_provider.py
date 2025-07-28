"""OpenAI and generic HTTP provider implementation."""

import logging
from typing import Dict, Any

from .base import BaseProvider
from ..utils.http import create_session_with_retries


class OpenAIProvider(BaseProvider):
    """OpenAI and generic HTTP API provider."""
    
    def call_api(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Call OpenAI-compatible API via HTTP."""
        session = create_session_with_retries()
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = session.post(self.base_url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logging.error(f"Error calling API for provider {self.get_provider_name()}: {e}")
            return {'error': str(e)}
    
    def get_provider_name(self) -> str:
        return "openai"


class AnthropicProvider(OpenAIProvider):
    """Anthropic API provider."""
    
    def get_provider_name(self) -> str:
        return "anthropic"