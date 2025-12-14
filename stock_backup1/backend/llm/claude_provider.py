"""Anthropic Claude provider implementation."""
from typing import Dict, Any, Optional
from .base import BaseLLM


class ClaudeProvider(BaseLLM):
    """Anthropic Claude provider implementation."""

    @property
    def name(self) -> str:
        return "claude"

    @property
    def model(self) -> str:
        return self.config.get("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")

    def _validate_config(self) -> None:
        """Validate Claude configuration."""
        api_key = self.config.get("CLAUDE_API_KEY", "")
        if not api_key:
            raise ValueError("CLAUDE_API_KEY is required for Claude provider")

    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate response using Anthropic Claude API."""
        try:
            from anthropic import Anthropic
        except ImportError:
            raise ImportError(
                "anthropic package is required. Install with: pip install anthropic"
            )

        client = Anthropic(api_key=self.config["CLAUDE_API_KEY"])

        formatted_prompt = self._format_prompt(prompt, context)

        response = client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=self._build_system_prompt(),
            messages=[
                {"role": "user", "content": formatted_prompt}
            ]
        )

        return self.clean_response(response.content[0].text)

