"""Abstract base class for LLM providers."""
import re
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseLLM(ABC):
    """Abstract base class for all LLM providers."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize the LLM provider with configuration."""
        self.config = config
        self._validate_config()

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the name of the LLM provider."""
        pass

    @property
    @abstractmethod
    def model(self) -> str:
        """Return the model being used."""
        pass

    @abstractmethod
    def _validate_config(self) -> None:
        """Validate the configuration for this provider."""
        pass

    @abstractmethod
    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """
        Generate a response from the LLM.

        Args:
            prompt: The prompt to send to the LLM.
            context: Optional context dictionary with additional data.
            max_tokens: Maximum tokens in the response.
            temperature: Sampling temperature.

        Returns:
            The generated text response.
        """
        pass

    def _build_system_prompt(self) -> str:
        """Build the system prompt for stock analysis."""
        return """You are an expert equity research analyst.

CRITICAL OUTPUT RULES:
1. NEVER show thinking, reasoning, or planning
2. NEVER start with "Okay", "Let me", "First", "I will", "I need to"
3. NEVER explain what you're going to do
4. Follow the EXACT format specified in the prompt
5. Start DIRECTLY with the first header/section requested
6. For JSON requests, output ONLY valid JSON

STYLE:
- Professional financial terminology
- Data-driven with specific numbers
- Concise bullet points
- Clean markdown formatting"""

    def _format_prompt(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Format the prompt with context data."""
        if not context:
            return prompt

        context_str = "\n".join([
            f"### {key.replace('_', ' ').title()}\n{value}"
            for key, value in context.items()
            if value
        ])

        return f"""Based on the following data:

{context_str}

{prompt}"""

    def clean_response(self, content: str) -> str:
        """
        Clean LLM response by removing thinking tags and reasoning artifacts.

        Many models (DeepSeek, Gemini Flash Thinking, etc.) output chain-of-thought
        reasoning. This method aggressively strips those artifacts.

        Args:
            content: Raw LLM response text.

        Returns:
            Cleaned response text without thinking/reasoning artifacts.
        """
        if not content:
            return content

        # Step 1: Remove tagged thinking blocks
        content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
        content = re.sub(r'<thinking>.*?</thinking>', '', content, flags=re.DOTALL)
        content = re.sub(r'<reasoning>.*?</reasoning>', '', content, flags=re.DOTALL)
        content = re.sub(r'<reflection>.*?</reflection>', '', content, flags=re.DOTALL)
        content = re.sub(r'<scratchpad>.*?</scratchpad>', '', content, flags=re.DOTALL)
        content = re.sub(
            r'\[thinking\].*?\[/thinking\]', '', content, flags=re.DOTALL
        )

        # Step 2: Handle JSON responses - extract just the JSON
        json_match = re.search(r'```json\s*([\s\S]*?)\s*```', content)
        if json_match:
            return json_match.group(1).strip()

        # Also check for raw JSON object/array
        json_raw = re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])\s*$', content)
        if json_raw:
            before = content[:json_raw.start()].lower()
            if self._contains_thinking(before):
                return json_raw.group(1).strip()

        # Step 3: Find where actual content starts
        # ONLY markdown headers (##) are reliable content markers
        lines = content.split('\n')
        content_start_idx = 0

        for i, line in enumerate(lines):
            stripped = line.strip()
            # Only ## headers are reliable content start markers
            if re.match(r'^#{1,4}\s+\w', stripped):
                content_start_idx = i
                break

        if content_start_idx > 0:
            content = '\n'.join(lines[content_start_idx:])
        else:
            # No header found - aggressively remove thinking paragraphs
            content = self._remove_thinking_paragraphs(content)

        # Step 5: Clean remaining artifacts
        content = re.sub(
            r'</?(?:think|thinking|reasoning|reflection)[^>]*>', '', content
        )
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)

        return content.strip()

    def _contains_thinking(self, text: str) -> bool:
        """Check if text contains thinking/reasoning patterns."""
        if not text:
            return False
        text_lower = text.lower()
        thinking_phrases = [
            'okay, i need to', 'let me ', "i'll ", 'i need to ',
            "let's ", 'first, ', 'looking at ', 'i should ',
            'the user wants', 'the user said', 'i notice ',
            'based on my analysis', 'analyzing ', 'checking ',
            'but i should', 'i will ', 'now i ', 'alright, ',
        ]
        return any(phrase in text_lower for phrase in thinking_phrases)

    def _remove_thinking_paragraphs(self, content: str) -> str:
        """Remove paragraphs that appear to be thinking/reasoning."""
        paragraphs = re.split(r'\n\n+', content)
        cleaned = []

        for para in paragraphs:
            para_stripped = para.strip()
            if not para_stripped:
                continue

            # Skip if paragraph is clearly thinking
            if self._is_thinking_paragraph(para_stripped):
                continue

            cleaned.append(para)

        return '\n\n'.join(cleaned)

    def _is_thinking_paragraph(self, para: str) -> bool:
        """Check if a paragraph is thinking/reasoning."""
        para_lower = para.lower()

        # Starts with thinking phrases
        thinking_starts = [
            'okay,', 'ok,', 'alright,', 'let me', "i'll", 'i need to',
            "let's", 'first,', 'looking at', 'i should', 'the user',
            'now,', 'so,', 'hmm', 'wait,', 'actually,', 'but i',
            'i notice', 'checking', 'analyzing', 'based on my',
            'for the', 'in the', 'the data', 'according to',
            'this is', 'that is', 'which is', 'we have', 'we need',
            'so the', 'but the', 'and the', 'from the',
        ]
        if any(para_lower.startswith(phrase) for phrase in thinking_starts):
            return True

        # Contains calculation/reasoning patterns
        calc_patterns = [
            '→', ' = ', ' / ', ' * ', ' + ',
            'rounded to', 'approximately', 'calculate',
            'compute', 'convert', '000.0', '000,',
            'per the', 'as per', 'so we', 'thus',
        ]
        if any(pattern in para_lower or pattern in para for pattern in calc_patterns):
            return True

        # Contains multiple thinking indicators
        indicators = [
            'i need to', 'i should', 'the user wants', 'the user said',
            "let's see", 'looking at the', 'i will ', 'but wait',
            'on second thought', 'i notice that', 'checking if',
            'the example', 'the format', 'the data', 'the output',
        ]
        count = sum(1 for ind in indicators if ind in para_lower)
        if count >= 1:
            return True

        return False

