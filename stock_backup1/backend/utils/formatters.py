"""Data formatting utilities."""
from typing import Union, Optional


def format_number(
    value: Union[int, float, None],
    precision: int = 2,
    suffix: str = ""
) -> str:
    """
    Format a number with thousands separators and optional suffix.

    Args:
        value: Number to format.
        precision: Decimal places.
        suffix: Optional suffix (e.g., "Cr", "M").

    Returns:
        Formatted string.
    """
    if value is None:
        return "N/A"

    try:
        if abs(value) >= 1e12:
            return f"{value / 1e12:,.{precision}f}T{suffix}"
        elif abs(value) >= 1e9:
            return f"{value / 1e9:,.{precision}f}B{suffix}"
        elif abs(value) >= 1e7:
            return f"{value / 1e7:,.{precision}f}Cr{suffix}"
        elif abs(value) >= 1e6:
            return f"{value / 1e6:,.{precision}f}M{suffix}"
        elif abs(value) >= 1e5:
            return f"{value / 1e5:,.{precision}f}L{suffix}"
        else:
            return f"{value:,.{precision}f}{suffix}"
    except (ValueError, TypeError):
        return "N/A"


def format_percentage(
    value: Union[float, None],
    precision: int = 2
) -> str:
    """
    Format a value as percentage.

    Args:
        value: Value to format (0.15 = 15%).
        precision: Decimal places.

    Returns:
        Formatted percentage string.
    """
    if value is None:
        return "N/A"

    try:
        # Check if value is already in percentage form
        if abs(value) < 5:
            return f"{value * 100:.{precision}f}%"
        else:
            return f"{value:.{precision}f}%"
    except (ValueError, TypeError):
        return "N/A"


def format_currency(
    value: Union[int, float, None],
    currency: str = "INR",
    precision: int = 2
) -> str:
    """
    Format a value as currency.

    Args:
        value: Value to format.
        currency: Currency code.
        precision: Decimal places.

    Returns:
        Formatted currency string.
    """
    if value is None:
        return "N/A"

    symbols = {
        "INR": "₹",
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
    }

    symbol = symbols.get(currency, currency + " ")

    try:
        formatted = format_number(value, precision)
        return f"{symbol}{formatted}"
    except (ValueError, TypeError):
        return "N/A"


def format_market_cap(value: Union[int, float, None], currency: str = "INR") -> str:
    """
    Format market cap with appropriate scale.

    Args:
        value: Market cap value.
        currency: Currency code.

    Returns:
        Formatted market cap string.
    """
    if value is None:
        return "N/A"

    symbols = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}
    symbol = symbols.get(currency, "")

    try:
        if value >= 1e12:
            return f"{symbol}{value / 1e12:.2f} Trillion"
        elif value >= 1e9:
            return f"{symbol}{value / 1e9:.2f} Billion"
        elif value >= 1e7:
            return f"{symbol}{value / 1e7:.2f} Crore"
        elif value >= 1e6:
            return f"{symbol}{value / 1e6:.2f} Million"
        else:
            return f"{symbol}{value:,.0f}"
    except (ValueError, TypeError):
        return "N/A"

