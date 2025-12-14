"""Ticker resolution service using Yahoo Finance and Screener.in search APIs."""
import requests
import yfinance as yf
from typing import Optional, List, Dict, Any


class TickerResolver:
    """Service to resolve user input to valid stock ticker symbols dynamically."""

    EXCHANGE_SUFFIXES = [".NS", ".BO", ".L", ".DE", ".PA", ".HK", ".TO"]
    INDIAN_EXCHANGES = ["NSI", "BSE", "NSE", "BOM"]
    SCREENER_SEARCH_URL = "https://www.screener.in/api/company/search/"

    def __init__(self):
        """Initialize the ticker resolver."""
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
        })

    def resolve(self, query: str) -> Dict[str, Any]:
        """
        Resolve user input to a valid ticker symbol using Yahoo Finance search.

        Args:
            query: User input - could be company name, ticker, or partial match.

        Returns:
            Dictionary with resolved ticker info and confidence level.
        """
        if not query or not query.strip():
            return {
                "success": False,
                "ticker": None,
                "error": "Empty query provided",
                "suggestions": [],
            }

        query = query.strip()
        original_query = query
        query_upper = query.upper()

        # Step 1: Check if already a valid ticker (quick validation)
        if self._is_valid_ticker(query_upper):
            return {
                "success": True,
                "ticker": query_upper,
                "original_query": original_query,
                "match_type": "exact_ticker",
            }

        # Step 2: Try with Indian exchange suffixes first
        resolved = self._try_indian_exchanges(query_upper)
        if resolved:
            return {
                "success": True,
                "ticker": resolved,
                "original_query": original_query,
                "match_type": "exchange_suffix",
            }

        # Step 3: Search Screener.in (best for Indian stocks)
        screener_results = self._search_screener(query)
        if screener_results:
            best_match = screener_results[0]
            return {
                "success": True,
                "ticker": best_match["symbol"],
                "name": best_match.get("name", ""),
                "exchange": "NSE",
                "original_query": original_query,
                "match_type": "screener_search",
                "suggestions": screener_results[:5],
            }

        # Step 4: Fallback to Yahoo Finance search API
        yahoo_results = self._search_yahoo_finance(query)
        if yahoo_results:
            best_match = yahoo_results[0]
            return {
                "success": True,
                "ticker": best_match["symbol"],
                "name": best_match.get("name", ""),
                "exchange": best_match.get("exchange", ""),
                "original_query": original_query,
                "match_type": "yahoo_search",
                "suggestions": yahoo_results[:5],
            }

        # Step 5: Return failure with empty suggestions
        return {
            "success": False,
            "ticker": None,
            "original_query": original_query,
            "error": f"Could not find ticker for '{original_query}'",
            "suggestions": [],
        }

    def _is_valid_ticker(self, symbol: str) -> bool:
        """Quick check if a ticker symbol returns valid data."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            # Check for valid price data or company name
            has_price = info.get("regularMarketPrice") or info.get("currentPrice")
            has_name = info.get("longName") or info.get("shortName")
            return bool(has_price or has_name)
        except Exception:
            return False

    def _try_indian_exchanges(self, symbol: str) -> Optional[str]:
        """Try adding Indian exchange suffixes (.NS, .BO) to find valid ticker."""
        # Remove any existing suffix first
        base_symbol = symbol
        for suffix in self.EXCHANGE_SUFFIXES:
            if symbol.endswith(suffix):
                return symbol if self._is_valid_ticker(symbol) else None

        # Try NSE first (more common), then BSE
        for suffix in [".NS", ".BO"]:
            test_ticker = f"{base_symbol}{suffix}"
            if self._is_valid_ticker(test_ticker):
                return test_ticker

        return None

    def _search_screener(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for Indian stocks using Screener.in API.

        Args:
            query: Search query string.

        Returns:
            List of matching ticker results.
        """
        try:
            response = self.session.get(
                self.SCREENER_SEARCH_URL,
                params={"q": query},
                timeout=5
            )
            if response.status_code != 200:
                return []

            data = response.json()
            results = []

            for item in data[:10]:
                # Extract symbol from URL: /company/SYMBOL/ or /company/SYMBOL/consolidated/
                url = item.get("url", "")
                symbol = self._extract_symbol_from_url(url)

                if symbol:
                    results.append({
                        "symbol": f"{symbol}.NS",  # Add NSE suffix
                        "name": item.get("name", ""),
                        "exchange": "NSE",
                        "type": "EQUITY",
                        "url": f"https://www.screener.in{url}",
                    })

            return results

        except Exception:
            return []

    def _extract_symbol_from_url(self, url: str) -> str:
        """Extract stock symbol from Screener.in URL."""
        # URL format: /company/SYMBOL/ or /company/SYMBOL/consolidated/
        import re
        match = re.search(r'/company/([A-Za-z0-9\-]+)/?', url)
        if match:
            return match.group(1).upper()
        return ""

    def _search_yahoo_finance(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for tickers using Yahoo Finance search API.

        Args:
            query: Search query string.

        Returns:
            List of matching ticker results.
        """
        try:
            # Use yfinance's Search class
            from yfinance import Search
            search = Search(query)

            results = []

            # Get quotes from search results
            if hasattr(search, 'quotes') and search.quotes:
                for quote in search.quotes:
                    results.append({
                        "symbol": quote.get("symbol", ""),
                        "name": quote.get("longname") or quote.get("shortname", ""),
                        "exchange": quote.get("exchange", ""),
                        "type": quote.get("quoteType", ""),
                    })

            # Prioritize Indian stocks if query seems Indian
            results = self._prioritize_results(results, query)

            return results

        except ImportError:
            # Fallback: Use direct API call if Search class not available
            return self._search_yahoo_finance_fallback(query)
        except Exception:
            return self._search_yahoo_finance_fallback(query)

    def _search_yahoo_finance_fallback(self, query: str) -> List[Dict[str, Any]]:
        """Fallback search using requests if yfinance Search unavailable."""
        try:
            import requests

            url = "https://query2.finance.yahoo.com/v1/finance/search"
            params = {
                "q": query,
                "quotesCount": 10,
                "newsCount": 0,
                "enableFuzzyQuery": True,
                "quotesQueryId": "tss_match_phrase_query",
            }
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
            }

            response = requests.get(url, params=params, headers=headers, timeout=5)
            response.raise_for_status()
            data = response.json()

            results = []
            for quote in data.get("quotes", []):
                results.append({
                    "symbol": quote.get("symbol", ""),
                    "name": quote.get("longname") or quote.get("shortname", ""),
                    "exchange": quote.get("exchange", ""),
                    "type": quote.get("quoteType", ""),
                })

            return self._prioritize_results(results, query)

        except Exception:
            return []

    def _prioritize_results(
        self, results: List[Dict[str, Any]], query: str
    ) -> List[Dict[str, Any]]:
        """
        Prioritize search results based on relevance.

        Indian stocks (.NS, .BO) are prioritized for Indian-sounding queries.
        """
        if not results:
            return results

        def score(item: Dict[str, Any]) -> int:
            symbol = item.get("symbol", "")
            exchange = item.get("exchange", "")
            name = item.get("name", "").lower()
            query_lower = query.lower()

            score_val = 0

            # Exact symbol match gets highest priority
            if symbol.upper().startswith(query.upper()):
                score_val += 100

            # Name contains query
            if query_lower in name:
                score_val += 50

            # Indian exchange preference for Indian stocks
            if exchange in self.INDIAN_EXCHANGES or symbol.endswith((".NS", ".BO")):
                score_val += 30

            # Equity type preferred over other types
            if item.get("type") == "EQUITY":
                score_val += 20

            return score_val

        return sorted(results, key=score, reverse=True)

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for tickers without resolving - just return matches.

        Combines results from Screener.in (Indian) and Yahoo Finance (global).

        Args:
            query: Search query string.
            limit: Maximum number of results to return.

        Returns:
            List of matching ticker results.
        """
        # Get results from both sources
        screener_results = self._search_screener(query)
        yahoo_results = self._search_yahoo_finance(query)

        # Combine and deduplicate by symbol
        seen_symbols = set()
        combined = []

        # Screener results first (Indian stocks priority)
        for item in screener_results:
            symbol = item.get("symbol", "")
            if symbol and symbol not in seen_symbols:
                seen_symbols.add(symbol)
                item["source"] = "screener"
                combined.append(item)

        # Then Yahoo results
        for item in yahoo_results:
            symbol = item.get("symbol", "")
            if symbol and symbol not in seen_symbols:
                seen_symbols.add(symbol)
                item["source"] = "yahoo"
                combined.append(item)

        return combined[:limit]


def get_ticker_from_query(query: str) -> Dict[str, Any]:
    """
    Convenience function to resolve a query to a ticker.

    Args:
        query: User input string.

    Returns:
        Dictionary with resolution result.
    """
    resolver = TickerResolver()
    return resolver.resolve(query)
