"""Stock screener service with AI-powered natural language parsing."""
from typing import Dict, Any, List, Optional
import yfinance as yf
from llm.factory import LLMFactory
from utils.timing import timed
from utils.json_extractor import extract_json


# Cache of NIFTY 500 stocks (simplified universe)
STOCK_UNIVERSE = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS", "ITC.NS",
    "LT.NS", "AXISBANK.NS", "ASIANPAINT.NS", "MARUTI.NS", "TITAN.NS",
    "SUNPHARMA.NS", "ULTRACEMCO.NS", "WIPRO.NS", "BAJFINANCE.NS", "HCLTECH.NS",
    "NESTLEIND.NS", "BAJAJFINSV.NS", "POWERGRID.NS", "NTPC.NS", "ONGC.NS",
    "TATAMOTORS.NS", "M&M.NS", "COALINDIA.NS", "TECHM.NS", "JSWSTEEL.NS",
    "TATASTEEL.NS", "ADANIENT.NS", "ADANIPORTS.NS", "DRREDDY.NS", "DIVISLAB.NS",
    "CIPLA.NS", "BRITANNIA.NS", "EICHERMOT.NS", "INDUSINDBK.NS", "APOLLOHOSP.NS",
    "HEROMOTOCO.NS", "TATACONSUM.NS", "SBILIFE.NS", "BAJAJ-AUTO.NS", "GRASIM.NS",
    "HINDALCO.NS", "BPCL.NS", "VEDL.NS", "SHREECEM.NS", "PIDILITIND.NS"
]


class ScreenerService:
    """Service for AI-powered stock screening."""

    def __init__(self, llm_factory: LLMFactory):
        """Initialize with LLM factory."""
        self.llm_factory = llm_factory
        self._stock_data_cache: Dict[str, Dict] = {}

    @timed()
    def parse_query_to_filters(
        self,
        query: str,
        provider: str = None
    ) -> Dict[str, Any]:
        """
        Parse natural language query to structured filters using LLM.

        Args:
            query: Natural language screening query.
            provider: LLM provider to use.

        Returns:
            Dictionary with parsed filters.
        """
        llm = self.llm_factory.create(provider)

        prompt = """Parse the stock screening query into filters.

IMPORTANT: Respond with ONLY the JSON object. No explanations.

Available filters:
- sector: string (e.g., "Technology", "Financial Services", "Healthcare")
- industry: string (e.g., "Software", "Banks", "Pharmaceuticals")
- min_pe, max_pe: number (P/E ratio range)
- min_pb, max_pb: number (P/B ratio range)
- min_roe: number (minimum ROE percentage, e.g., 15 means 15%)
- min_revenue_growth: number (minimum revenue growth %)
- max_debt_to_equity: number (maximum D/E ratio)
- min_market_cap: number (in crores, e.g., 10000 for 10k Cr)
- max_market_cap: number (in crores)
- min_dividend_yield: number (percentage)

Return ONLY this JSON:
```json
{
    "filters": {
        "sector": null,
        "industry": null,
        "min_pe": null,
        "max_pe": null,
        "min_roe": null,
        "max_debt_to_equity": null,
        "min_market_cap": null,
        "max_market_cap": null
    },
    "interpreted_query": "Brief description of what was understood"
}
```

Set values to null if not mentioned in query."""

        response = llm.generate(prompt, context={"query": query})
        
        default = {
            "filters": {},
            "interpreted_query": query
        }
        return extract_json(response, default)

    def _get_stock_metrics(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Fetch metrics for a single stock with caching."""
        if symbol in self._stock_data_cache:
            return self._stock_data_cache[symbol]
        
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            if not info.get("regularMarketPrice"):
                return None
            
            metrics = {
                "symbol": symbol,
                "name": info.get("longName", info.get("shortName", symbol)),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
                "market_cap": info.get("marketCap"),
                "pe_ratio": info.get("trailingPE"),
                "pb_ratio": info.get("priceToBook"),
                "roe": info.get("returnOnEquity"),
                "revenue_growth": info.get("revenueGrowth"),
                "debt_to_equity": info.get("debtToEquity"),
                "dividend_yield": info.get("dividendYield"),
                "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
                "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
            }
            
            self._stock_data_cache[symbol] = metrics
            return metrics
        except Exception:
            return None

    def _matches_filters(self, stock: Dict, filters: Dict) -> bool:
        """Check if stock matches all filters."""
        if not stock:
            return False
        
        # Sector filter
        if filters.get("sector"):
            if filters["sector"].lower() not in stock.get("sector", "").lower():
                return False
        
        # Industry filter
        if filters.get("industry"):
            if filters["industry"].lower() not in stock.get("industry", "").lower():
                return False
        
        # P/E filters
        pe = stock.get("pe_ratio")
        if pe is not None:
            if filters.get("min_pe") and pe < filters["min_pe"]:
                return False
            if filters.get("max_pe") and pe > filters["max_pe"]:
                return False
        elif filters.get("min_pe") or filters.get("max_pe"):
            return False  # PE required but not available
        
        # P/B filters
        pb = stock.get("pb_ratio")
        if pb is not None:
            if filters.get("min_pb") and pb < filters["min_pb"]:
                return False
            if filters.get("max_pb") and pb > filters["max_pb"]:
                return False
        
        # ROE filter (stored as decimal, e.g., 0.15 for 15%)
        roe = stock.get("roe")
        if filters.get("min_roe"):
            if roe is None:
                return False
            if roe * 100 < filters["min_roe"]:
                return False
        
        # Debt to Equity filter
        de = stock.get("debt_to_equity")
        if filters.get("max_debt_to_equity"):
            if de is None:
                return False
            if de > filters["max_debt_to_equity"]:
                return False
        
        # Market cap filters (in crores for Indian stocks)
        mcap = stock.get("market_cap")
        if mcap is not None:
            mcap_cr = mcap / 10000000  # Convert to crores
            if filters.get("min_market_cap") and mcap_cr < filters["min_market_cap"]:
                return False
            if filters.get("max_market_cap") and mcap_cr > filters["max_market_cap"]:
                return False
        
        return True

    @timed()
    def screen_stocks(
        self,
        query: str,
        provider: str = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Screen stocks based on natural language query.

        Args:
            query: Natural language screening query.
            provider: LLM provider for parsing.
            limit: Maximum results to return.

        Returns:
            Dictionary with results and metadata.
        """
        # Parse query to filters
        parsed = self.parse_query_to_filters(query, provider)
        filters = parsed.get("filters", {})
        
        # Screen stocks
        results = []
        for symbol in STOCK_UNIVERSE:
            stock = self._get_stock_metrics(symbol)
            if stock and self._matches_filters(stock, filters):
                results.append(stock)
                if len(results) >= limit:
                    break
        
        # Sort by market cap descending
        results.sort(key=lambda x: x.get("market_cap") or 0, reverse=True)
        
        return {
            "query": query,
            "interpreted_query": parsed.get("interpreted_query", query),
            "filters_applied": filters,
            "results": results,
            "count": len(results),
            "universe_size": len(STOCK_UNIVERSE)
        }

    def get_available_filters(self) -> Dict[str, Any]:
        """Return available filter options."""
        return {
            "filters": [
                {"name": "sector", "type": "string", "description": "Filter by sector"},
                {"name": "industry", "type": "string", "description": "Filter by industry"},
                {"name": "min_pe", "type": "number", "description": "Minimum P/E ratio"},
                {"name": "max_pe", "type": "number", "description": "Maximum P/E ratio"},
                {"name": "min_pb", "type": "number", "description": "Minimum P/B ratio"},
                {"name": "max_pb", "type": "number", "description": "Maximum P/B ratio"},
                {"name": "min_roe", "type": "number", "description": "Minimum ROE (%)"},
                {"name": "max_debt_to_equity", "type": "number", "description": "Max D/E ratio"},
                {"name": "min_market_cap", "type": "number", "description": "Min market cap (Cr)"},
                {"name": "max_market_cap", "type": "number", "description": "Max market cap (Cr)"},
            ],
            "example_queries": [
                "Find IT stocks with PE below 25",
                "Banks with ROE above 15% and low debt",
                "Large cap pharma companies",
                "Midcap stocks with high dividend yield",
                "Technology stocks with PE below 30 and ROE above 20%"
            ]
        }
