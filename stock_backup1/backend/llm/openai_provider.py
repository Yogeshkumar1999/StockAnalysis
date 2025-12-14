"""OpenAI GPT provider implementation."""
from typing import Dict, Any, Optional
from .base import BaseLLM


class OpenAIProvider(BaseLLM):
    """OpenAI GPT provider implementation."""

    @property
    def name(self) -> str:
        return "openai"

    @property
    def model(self) -> str:
        return self.config.get("OPENAI_MODEL", "gpt-4-turbo")

    def _validate_config(self) -> None:
        """Validate OpenAI configuration."""
        api_key = self.config.get("OPENAI_API_KEY", "")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required for OpenAI provider")

    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate response using OpenAI API."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("openai package is required. Install with: pip install openai")

        client = OpenAI(api_key=self.config["OPENAI_API_KEY"])

        formatted_prompt = self._format_prompt(prompt, context)

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self._build_system_prompt()},
                {"role": "user", "content": formatted_prompt}
            ],
            max_tokens=max_tokens,
            temperature=temperature
        )

        return self.clean_response(response.choices[0].message.content)

