"""LM Studio local LLM provider implementation."""
import logging
from typing import Dict, Any, Optional
import requests
from .base import BaseLLM

# Set up logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Add console handler if not already present
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)


class LMStudioProvider(BaseLLM):
    """LM Studio local LLM provider implementation (OpenAI-compatible API)."""

    @property
    def name(self) -> str:
        return "lmstudio"

    @property
    def model(self) -> str:
        configured = self.config.get("LMSTUDIO_MODEL", "")
        if configured and configured != "local-model":
            return configured
        # Auto-detect loaded model from LM Studio
        return self._get_loaded_model()

    @property
    def base_url(self) -> str:
        return self.config.get("LMSTUDIO_BASE_URL", "http://localhost:1234/v1")

    def _get_loaded_model(self) -> str:
        """Get the first available model from LM Studio."""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=5)
            if response.status_code == 200:
                data = response.json()
                models = data.get("data", [])
                if models:
                    # Return the first non-embedding model
                    for m in models:
                        model_id = m.get("id", "")
                        if "embed" not in model_id.lower():
                            logger.info(f"Auto-detected LM Studio model: {model_id}")
                            return model_id
                    # Fallback to first model
                    return models[0].get("id", "")
        except Exception as e:
            logger.warning(f"Could not auto-detect model: {e}")
        return ""

    def _validate_config(self) -> None:
        """Validate LM Studio configuration."""
        logger.info(f"LM Studio configured with base_url: {self.base_url}")

    def _check_server(self) -> bool:
        """Check if LM Studio server is running."""
        logger.debug(f"Checking LM Studio server at {self.base_url}/models")
        try:
            response = requests.get(
                f"{self.base_url}/models",
                timeout=5
            )
            if response.status_code == 200:
                logger.info("✅ LM Studio server is running")
                models = response.json()
                logger.debug(f"Available models: {models}")
                return True
            else:
                logger.warning(f"LM Studio returned status {response.status_code}")
                return False
        except requests.RequestException as e:
            logger.error(f"❌ Cannot connect to LM Studio: {e}")
            return False

    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate response using LM Studio's OpenAI-compatible API."""
        logger.info("=" * 50)
        logger.info("🚀 LM Studio generate() called")
        logger.info(f"   Model: {self.model}")
        logger.info(f"   Base URL: {self.base_url}")
        logger.info(f"   Max tokens: {max_tokens}, Temperature: {temperature}")
        
        if not self._check_server():
            raise ConnectionError(
                f"Cannot connect to LM Studio at {self.base_url}. "
                "Make sure LM Studio is running with the local server enabled."
            )

        formatted_prompt = self._format_prompt(prompt, context)
        logger.debug(f"Formatted prompt length: {len(formatted_prompt)} chars")
        logger.debug(f"Prompt preview: {formatted_prompt[:200]}...")

        try:
            logger.info("📤 Sending request to LM Studio...")
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": self._build_system_prompt()},
                        {"role": "user", "content": formatted_prompt}
                    ],
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "stream": False
                },
            )

            logger.info(f"📥 Response status: {response.status_code}")

            if response.status_code != 200:
                logger.error(f"❌ LM Studio API error: {response.text}")
                raise RuntimeError(f"LM Studio API error: {response.text}")

            data = response.json()
            content = data["choices"][0]["message"]["content"]

            # Clean up the response using base class method
            content = self.clean_response(content)

            logger.info("✅ LM Studio response received!")
            logger.info(f"   Response length: {len(content)} chars")
            logger.debug(f"   Response preview: {content[:300]}...")
            logger.info("=" * 50)

            return content

        except requests.RequestException as e:
            logger.error(f"❌ LM Studio request failed: {e}")
            raise RuntimeError(f"LM Studio request failed: {e}")
