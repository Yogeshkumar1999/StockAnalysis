"""Ollama local LLM provider implementation."""
import requests
from typing import Dict, Any, Optional
from .base import BaseLLM


class OllamaProvider(BaseLLM):
    """Ollama local LLM provider implementation."""

    @property
    def name(self) -> str:
        return "ollama"

    @property
    def model(self) -> str:
        return self.config.get("OLLAMA_MODEL", "llama3.1")

    @property
    def base_url(self) -> str:
        return self.config.get("OLLAMA_BASE_URL", "http://localhost:11434")

    def _validate_config(self) -> None:
        """Validate Ollama configuration."""
        # Ollama doesn't require API key, just check if server is reachable
        pass

    def _check_server(self) -> bool:
        """Check if Ollama server is running."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate response using local Ollama server."""
        if not self._check_server():
            raise ConnectionError(
                f"Cannot connect to Ollama server at {self.base_url}. "
                "Make sure Ollama is running."
            )

        formatted_prompt = self._format_prompt(prompt, context)

        full_prompt = f"{self._build_system_prompt()}\n\n{formatted_prompt}"

        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature
                }
            },
            timeout=120
        )

        if response.status_code != 200:
            raise RuntimeError(f"Ollama API error: {response.text}")

        return self.clean_response(response.json().get("response", ""))

