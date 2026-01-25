"""Portfolio management service with holdings tracking and XIRR calculation."""
from typing import Dict, Any, List, Optional
from datetime import datetime, date
import yfinance as yf
from scipy import optimize
import uuid

from utils.timing import timed


# In-memory storage for holdings (can be replaced with database later)
_holdings_store: Dict[str, Dict[str, Any]] = {}


class PortfolioService:
    """Service for managing stock portfolio and calculating returns."""

    def __init__(self):
        """Initialize the portfolio service."""
        self._price_cache: Dict[str, float] = {}

    def _get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol with caching."""
        if symbol in self._price_cache:
            return self._price_cache[symbol]
        
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            price = info.get("currentPrice") or info.get("regularMarketPrice")
            if price:
                self._price_cache[symbol] = price
            return price
        except Exception:
            return None

    def _get_stock_info(self, symbol: str) -> Dict[str, Any]:
        """Get basic stock info for a symbol."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            return {
                "name": info.get("longName", info.get("shortName", symbol)),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
            }
        except Exception:
            return {"name": symbol, "sector": "N/A", "industry": "N/A", "current_price": None}

    def add_holding(
        self,
        ticker: str,
        quantity: float,
        buy_price: float,
        buy_date: str
    ) -> Dict[str, Any]:
        """
        Add a new holding to the portfolio.

        Args:
            ticker: Stock ticker symbol.
            quantity: Number of shares.
            buy_price: Purchase price per share.
            buy_date: Purchase date (YYYY-MM-DD).

        Returns:
            The created holding with ID.
        """
        holding_id = str(uuid.uuid4())[:8]
        
        # Normalize ticker
        ticker = ticker.upper().strip()
        
        holding = {
            "id": holding_id,
            "ticker": ticker,
            "quantity": quantity,
            "buy_price": buy_price,
            "buy_date": buy_date,
            "invested_value": quantity * buy_price,
            "created_at": datetime.now().isoformat()
        }
        
        _holdings_store[holding_id] = holding
        return holding

    def remove_holding(self, holding_id: str) -> bool:
        """
        Remove a holding from the portfolio.

        Args:
            holding_id: ID of the holding to remove.

        Returns:
            True if removed, False if not found.
        """
        if holding_id in _holdings_store:
            del _holdings_store[holding_id]
            return True
        return False

    def update_holding(
        self,
        holding_id: str,
        quantity: float = None,
        buy_price: float = None,
        buy_date: str = None
    ) -> Optional[Dict[str, Any]]:
        """Update an existing holding."""
        if holding_id not in _holdings_store:
            return None
        
        holding = _holdings_store[holding_id]
        
        if quantity is not None:
            holding["quantity"] = quantity
        if buy_price is not None:
            holding["buy_price"] = buy_price
        if buy_date is not None:
            holding["buy_date"] = buy_date
        
        # Recalculate invested value
        holding["invested_value"] = holding["quantity"] * holding["buy_price"]
        
        return holding

    @timed()
    def get_holdings(self) -> List[Dict[str, Any]]:
        """
        Get all holdings with current values and P&L.

        Returns:
            List of holdings with calculated P&L.
        """
        holdings = []
        
        for holding in _holdings_store.values():
            ticker = holding["ticker"]
            stock_info = self._get_stock_info(ticker)
            current_price = stock_info.get("current_price")
            
            if current_price:
                current_value = holding["quantity"] * current_price
                pnl = current_value - holding["invested_value"]
                pnl_percent = (pnl / holding["invested_value"]) * 100 if holding["invested_value"] > 0 else 0
            else:
                current_value = None
                pnl = None
                pnl_percent = None
            
            holdings.append({
                **holding,
                "name": stock_info.get("name", ticker),
                "sector": stock_info.get("sector", "N/A"),
                "current_price": current_price,
                "current_value": current_value,
                "pnl": pnl,
                "pnl_percent": pnl_percent,
            })
        
        return holdings

    def _calculate_xirr(self, cash_flows: List[tuple]) -> Optional[float]:
        """
        Calculate XIRR (Extended Internal Rate of Return).

        Args:
            cash_flows: List of (date, amount) tuples where outflows are negative.

        Returns:
            XIRR as a decimal (e.g., 0.12 for 12%).
        """
        if len(cash_flows) < 2:
            return None
        
        # Sort by date
        cash_flows = sorted(cash_flows, key=lambda x: x[0])
        dates = [cf[0] for cf in cash_flows]
        amounts = [cf[1] for cf in cash_flows]
        
        # Days from first date
        first_date = dates[0]
        days = [(d - first_date).days for d in dates]
        
        def xnpv(rate, days, amounts):
            """Calculate XNPV for a given rate."""
            return sum(amount / ((1 + rate) ** (day / 365)) for day, amount in zip(days, amounts))
        
        try:
            # Use Newton's method to find the rate
            xirr = optimize.newton(lambda r: xnpv(r, days, amounts), 0.1, maxiter=100)
            return xirr
        except Exception:
            return None

    @timed()
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """
        Get portfolio summary with total values and XIRR.

        Returns:
            Portfolio summary dictionary.
        """
        holdings = self.get_holdings()
        
        if not holdings:
            return {
                "total_invested": 0,
                "total_current_value": 0,
                "total_pnl": 0,
                "total_pnl_percent": 0,
                "xirr": None,
                "holdings_count": 0,
                "sector_allocation": {},
            }
        
        total_invested = sum(h["invested_value"] for h in holdings)
        total_current_value = sum(h["current_value"] or 0 for h in holdings)
        total_pnl = total_current_value - total_invested
        total_pnl_percent = (total_pnl / total_invested * 100) if total_invested > 0 else 0
        
        # Calculate sector allocation
        sector_values: Dict[str, float] = {}
        for h in holdings:
            sector = h.get("sector", "Other")
            sector_values[sector] = sector_values.get(sector, 0) + (h["current_value"] or 0)
        
        sector_allocation = {}
        if total_current_value > 0:
            for sector, value in sector_values.items():
                sector_allocation[sector] = {
                    "value": value,
                    "percent": (value / total_current_value) * 100
                }
        
        # Calculate XIRR
        cash_flows = []
        for h in holdings:
            try:
                buy_date = datetime.strptime(h["buy_date"], "%Y-%m-%d").date()
                # Investment is a negative cash flow
                cash_flows.append((buy_date, -h["invested_value"]))
            except Exception:
                pass
        
        # Add current value as positive cash flow (today)
        if total_current_value > 0:
            cash_flows.append((date.today(), total_current_value))
        
        xirr = self._calculate_xirr(cash_flows)
        xirr_percent = xirr * 100 if xirr else None
        
        return {
            "total_invested": total_invested,
            "total_current_value": total_current_value,
            "total_pnl": total_pnl,
            "total_pnl_percent": total_pnl_percent,
            "xirr": xirr_percent,
            "holdings_count": len(holdings),
            "sector_allocation": sector_allocation,
        }

    def clear_all(self) -> None:
        """Clear all holdings (for testing)."""
        global _holdings_store
        _holdings_store = {}
