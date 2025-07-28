"""NVIDIA provider implementation."""

import logging
from typing import Dict, Any
from openai import OpenAI

from .base import BaseProvider


class NvidiaProvider(BaseProvider):
    """NVIDIA NIM API provider using OpenAI SDK."""
    
    def __init__(self, api_key: str, base_url: str = "https://integrate.api.nvidia.com/v1"):
        super().__init__(api_key, base_url)
        self.client = OpenAI(base_url=base_url, api_key=api_key)
    
    def call_api(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Call NVIDIA API using OpenAI SDK."""
        try:
            model = payload.get("model", "deepseek-ai/deepseek-r1-distill-qwen-32b")
            messages = [{"role": "user", "content": payload.get("prompt", "")}]
            
            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=payload.get("temperature", 0.6),
                top_p=payload.get("top_p", 0.7),
                max_tokens=payload.get("max_tokens", 4096),
                stream=False
            )
            
            return {
                "choices": [{"message": {"content": completion.choices[0].message.content}}],
                "usage": completion.usage._asdict() if completion.usage else None
            }
        except Exception as e:
            logging.error(f"Error calling NVIDIA API: {e}")
            return {"error": str(e)}
    
    def call_api_streaming(self, payload: Dict[str, Any]):
        """Call NVIDIA API with streaming response."""
        try:
            model = payload.get("model", "deepseek-ai/deepseek-r1-distill-qwen-32b")
            messages = [{"role": "user", "content": payload.get("prompt", "")}]
            
            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=payload.get("temperature", 0.6),
                top_p=payload.get("top_p", 0.7),
                max_tokens=payload.get("max_tokens", 4096),
                stream=True
            )
            
            for chunk in completion:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logging.error(f"Error calling NVIDIA streaming API: {e}")
            yield f"Error: {str(e)}"
    
    def get_provider_name(self) -> str:
        return "nvidia"