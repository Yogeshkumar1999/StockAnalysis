"""Utility for extracting JSON from LLM responses that may contain reasoning."""
import json
import re
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def extract_json(response: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Extract JSON from LLM response that may contain thinking/reasoning.

    Args:
        response: Raw LLM response text.
        default: Default value to return if extraction fails.

    Returns:
        Extracted JSON as dictionary, or default if extraction fails.
    """
    if not response:
        return default or {}

    # Strategy 1: Try to find JSON code block (```json ... ```)
    json_block_match = re.search(
        r'```(?:json)?\s*(\{[\s\S]*?\})\s*```',
        response,
        re.IGNORECASE
    )
    if json_block_match:
        try:
            return json.loads(json_block_match.group(1))
        except json.JSONDecodeError:
            pass

    # Strategy 2: Find the last complete JSON object (models often put JSON at end)
    # This handles cases where thinking comes before the JSON
    json_objects = list(re.finditer(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response))
    if json_objects:
        # Try from the last match first (JSON usually at end)
        for match in reversed(json_objects):
            try:
                parsed = json.loads(match.group())
                # Validate it looks like our expected structure
                if _is_valid_analysis_json(parsed):
                    return parsed
            except json.JSONDecodeError:
                continue

    # Strategy 3: Find outermost braces
    start = response.find("{")
    end = response.rfind("}") + 1
    if start != -1 and end > start:
        try:
            return json.loads(response[start:end])
        except json.JSONDecodeError:
            # Try to fix common JSON issues
            json_str = response[start:end]
            fixed_json = _fix_json_string(json_str)
            try:
                return json.loads(fixed_json)
            except json.JSONDecodeError:
                pass

    # Strategy 4: Check if the entire response is valid JSON
    try:
        return json.loads(response.strip())
    except json.JSONDecodeError:
        pass

    logger.warning("Failed to extract JSON from LLM response")
    return default or {"raw": response[:1000], "extraction_failed": True}


def _is_valid_analysis_json(obj: Dict[str, Any]) -> bool:
    """Check if extracted JSON looks like a valid analysis response."""
    if not isinstance(obj, dict):
        return False
    # Check for common keys we expect
    expected_keys = [
        "pros", "cons", "risk_rating", "summary",
        "earnings_quality", "cash_conversion"
    ]
    return any(key in obj for key in expected_keys)


def _fix_json_string(json_str: str) -> str:
    """Try to fix common JSON formatting issues."""
    # Remove trailing commas before closing braces/brackets
    json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
    # Fix unescaped newlines in strings
    json_str = re.sub(r'(?<!\\)\n(?=[^"]*"[^"]*$)', r'\\n', json_str)
    # Remove control characters
    json_str = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', json_str)
    return json_str


def extract_json_array(
    response: str,
    default: Optional[list] = None
) -> list:
    """
    Extract JSON array from LLM response.

    Args:
        response: Raw LLM response text.
        default: Default value to return if extraction fails.

    Returns:
        Extracted JSON array, or default if extraction fails.
    """
    if not response:
        return default or []

    # Try to find JSON array code block
    array_block_match = re.search(
        r'```(?:json)?\s*(\[[\s\S]*?\])\s*```',
        response,
        re.IGNORECASE
    )
    if array_block_match:
        try:
            return json.loads(array_block_match.group(1))
        except json.JSONDecodeError:
            pass

    # Find outermost brackets
    start = response.find("[")
    end = response.rfind("]") + 1
    if start != -1 and end > start:
        try:
            return json.loads(response[start:end])
        except json.JSONDecodeError:
            pass

    return default or []

