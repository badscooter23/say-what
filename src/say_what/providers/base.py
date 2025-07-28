"""Base provider class for LLM API clients."""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url
    
    @abstractmethod
    def call_api(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Call the provider's API with the given payload."""
        pass
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Return the provider's name."""
        pass