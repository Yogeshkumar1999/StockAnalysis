"""Factory for creating LLM provider instances."""
from typing import Dict, Any, List
from .base import BaseLLM
from .openai_provider import OpenAIProvider
from .gemini_provider import GeminiProvider
from .claude_provider import ClaudeProvider
from .ollama_provider import OllamaProvider
from .lmstudio_provider import LMStudioProvider


class LLMFactory:
    """Factory class for creating LLM provider instances."""

    PROVIDERS = {
        "openai": OpenAIProvider,
        "gemini": GeminiProvider,
        "claude": ClaudeProvider,
        "ollama": OllamaProvider,
        "lmstudio": LMStudioProvider,
    }

    def __init__(self, config: Dict[str, Any]):
        """Initialize the factory with configuration."""
        self.config = config
        self._instances: Dict[str, BaseLLM] = {}

    def create(self, provider: str = None) -> BaseLLM:
        """
        Create or retrieve an LLM provider instance.

        Args:
            provider: The provider name. If None, uses config default.

        Returns:
            An instance of the requested LLM provider.

        Raises:
            ValueError: If the provider is not supported.
        """
        if provider is None:
            provider = self.config.get("LLM_PROVIDER", "openai")

        provider = provider.lower()

        if provider not in self.PROVIDERS:
            raise ValueError(
                f"Unknown provider: {provider}. "
                f"Available providers: {list(self.PROVIDERS.keys())}"
            )

        # Return cached instance if available
        if provider in self._instances:
            return self._instances[provider]

        # Create new instance
        provider_class = self.PROVIDERS[provider]
        instance = provider_class(self.config)
        self._instances[provider] = instance

        return instance

    def get_available_providers(self) -> List[str]:
        """Get list of available provider names."""
        return list(self.PROVIDERS.keys())

    def get_configured_providers(self) -> List[str]:
        """Get list of providers that have valid configuration."""
        configured = []

        for provider_name, provider_class in self.PROVIDERS.items():
            try:
                provider_class(self.config)
                configured.append(provider_name)
            except ValueError:
                # Provider not configured
                continue

        return configured

