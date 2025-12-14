"""Google Gemini provider implementation."""
from typing import Dict, Any, Optional
from .base import BaseLLM


class GeminiProvider(BaseLLM):
    """Google Gemini provider implementation."""

    @property
    def name(self) -> str:
        return "gemini"

    @property
    def model(self) -> str:
        return self.config.get("GEMINI_MODEL", "gemini-1.5-pro")

    def _validate_config(self) -> None:
        """Validate Gemini configuration."""
        api_key = self.config.get("GEMINI_API_KEY", "")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required for Gemini provider")

    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate response using Google Gemini API."""
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError(
                "google-generativeai package is required. "
                "Install with: pip install google-generativeai"
            )

        genai.configure(api_key=self.config["GEMINI_API_KEY"])

        model = genai.GenerativeModel(
            model_name=self.model,
            system_instruction=self._build_system_prompt()
        )

        formatted_prompt = self._format_prompt(prompt, context)

        generation_config = genai.GenerationConfig(
            max_output_tokens=max_tokens,
            temperature=temperature
        )

        response = model.generate_content(
            formatted_prompt,
            generation_config=generation_config
        )

        return self.clean_response(response.text)

