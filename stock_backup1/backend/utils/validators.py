"""Input validation utilities."""
import re
from typing import Tuple


def validate_ticker(ticker: str) -> Tuple[bool, str]:
    """
    Validate a stock ticker symbol.

    Args:
        ticker: Ticker symbol to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not ticker:
        return False, "Ticker is required"

    ticker = ticker.strip()

    if len(ticker) < 1:
        return False, "Ticker is too short"

    if len(ticker) > 20:
        return False, "Ticker is too long"

    # Allow alphanumeric, dots, and hyphens
    pattern = r"^[A-Za-z0-9\.\-]+$"
    if not re.match(pattern, ticker):
        return False, "Ticker contains invalid characters"

    return True, ""


def validate_provider(provider: str, available: list) -> Tuple[bool, str]:
    """
    Validate an LLM provider name.

    Args:
        provider: Provider name to validate.
        available: List of available providers.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not provider:
        return True, ""  # Use default

    provider = provider.lower()

    if provider not in available:
        return False, f"Invalid provider. Choose from: {available}"

    return True, ""

