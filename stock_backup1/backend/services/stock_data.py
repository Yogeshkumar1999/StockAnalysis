"""Stock data fetching service using yfinance."""
import yfinance as yf
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import pandas as pd

from utils.timing import timed


class StockDataService:
    """Service for fetching stock data using yfinance."""

    def __init__(self):
        """Initialize the stock data service."""
        self._cache: Dict[str, Any] = {}

    def get_ticker(self, symbol: str) -> yf.Ticker:
        """Get a yfinance Ticker object."""
        return yf.Ticker(symbol)

    @timed()
    def resolve_ticker(self, query: str) -> str:
        """
        Resolve a company name or ticker to a valid ticker symbol.

        Args:
            query: Company name or ticker symbol.

        Returns:
            Resolved ticker symbol.
        """
        query = query.strip().upper()

        # If already has exchange suffix, return as is
        if any(query.endswith(suffix) for suffix in [".NS", ".BO", ".L", ".DE"]):
            return query

        # Try common patterns for Indian stocks
        indian_tickers = [f"{query}.NS", f"{query}.BO"]
        for ticker in indian_tickers:
            try:
                info = yf.Ticker(ticker).info
                if info.get("regularMarketPrice"):
                    return ticker
            except Exception:
                continue

        # Try as US stock
        try:
            info = yf.Ticker(query).info
            if info.get("regularMarketPrice"):
                return query
        except Exception:
            pass

        return query

    def get_company_info(self, symbol: str) -> Dict[str, Any]:
        """
        Get comprehensive company information.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            Dictionary with company information.
        """
        ticker = self.get_ticker(symbol)
        info = ticker.info

        return {
            "symbol": symbol,
            "name": info.get("longName", info.get("shortName", "")),
            "sector": info.get("sector", ""),
            "industry": info.get("industry", ""),
            "country": info.get("country", ""),
            "website": info.get("website", ""),
            "description": info.get("longBusinessSummary", ""),
            "employees": info.get("fullTimeEmployees"),
            "market_cap": info.get("marketCap"),
            "enterprise_value": info.get("enterpriseValue"),
            "currency": info.get("currency", "INR"),
            "exchange": info.get("exchange", ""),
        }

    def get_financial_metrics(self, symbol: str) -> Dict[str, Any]:
        """
        Get key financial metrics.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            Dictionary with financial metrics.
        """
        ticker = self.get_ticker(symbol)
        info = ticker.info

        return {
            "current_price": info.get("currentPrice"),
            "previous_close": info.get("previousClose"),
            "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
            "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
            "pe_ratio": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE"),
            "pb_ratio": info.get("priceToBook"),
            "dividend_yield": info.get("dividendYield"),
            "eps": info.get("trailingEps"),
            "revenue": info.get("totalRevenue"),
            "revenue_growth": info.get("revenueGrowth"),
            "gross_margins": info.get("grossMargins"),
            "operating_margins": info.get("operatingMargins"),
            "profit_margins": info.get("profitMargins"),
            "roe": info.get("returnOnEquity"),
            "roa": info.get("returnOnAssets"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "quick_ratio": info.get("quickRatio"),
            "free_cash_flow": info.get("freeCashflow"),
            "operating_cash_flow": info.get("operatingCashflow"),
            "beta": info.get("beta"),
        }

    def get_earnings_data(self, symbol: str) -> Dict[str, Any]:
        """
        Get earnings data for the last 2 quarters.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            Dictionary with earnings data.
        """
        ticker = self.get_ticker(symbol)

        # Get quarterly earnings from income statement
        quarterly_earnings = []
        try:
            income_stmt = ticker.quarterly_income_stmt
            if income_stmt is not None and not income_stmt.empty:
                for col in income_stmt.columns[:4]:
                    period = str(col.date()) if hasattr(col, "date") else str(col)
                    revenue = income_stmt.loc["Total Revenue", col] if "Total Revenue" in income_stmt.index else None
                    net_income = income_stmt.loc["Net Income", col] if "Net Income" in income_stmt.index else None
                    quarterly_earnings.append({
                        "quarter": period,
                        "revenue": float(revenue) if revenue is not None else None,
                        "earnings": float(net_income) if net_income is not None else None,
                    })
        except Exception:
            pass

        # Get earnings history with surprises
        earnings_history = []
        try:
            history = ticker.earnings_history
            if history is not None and not history.empty:
                for _, row in history.iterrows():
                    earnings_history.append({
                        "quarter": row.get("Quarter"),
                        "eps_estimate": row.get("epsEstimate"),
                        "eps_actual": row.get("epsActual"),
                        "surprise_percent": row.get("surprisePercent"),
                    })
        except Exception:
            pass

        # Get analyst recommendations
        recommendations = []
        try:
            rec_df = ticker.recommendations
            if rec_df is not None and not rec_df.empty:
                recent = rec_df.tail(10)
                for _, row in recent.iterrows():
                    recommendations.append({
                        "firm": row.get("Firm", ""),
                        "grade": row.get("To Grade", ""),
                        "action": row.get("Action", ""),
                    })
        except Exception:
            pass

        return {
            "quarterly_earnings": quarterly_earnings,
            "earnings_history": earnings_history,
            "recommendations": recommendations,
        }

    def get_income_statement(self, symbol: str) -> List[Dict[str, Any]]:
        """Get income statement data."""
        ticker = self.get_ticker(symbol)
        statements = []

        try:
            income_stmt = ticker.quarterly_income_stmt
            if income_stmt is not None and not income_stmt.empty:
                for col in income_stmt.columns[:4]:
                    stmt = {"period": str(col.date()) if hasattr(col, "date") else str(col)}
                    for idx in income_stmt.index:
                        stmt[idx] = income_stmt.loc[idx, col]
                    statements.append(stmt)
        except Exception:
            pass

        return statements

    def get_balance_sheet(self, symbol: str) -> List[Dict[str, Any]]:
        """Get balance sheet data."""
        ticker = self.get_ticker(symbol)
        statements = []

        try:
            balance = ticker.quarterly_balance_sheet
            if balance is not None and not balance.empty:
                for col in balance.columns[:4]:
                    stmt = {"period": str(col.date()) if hasattr(col, "date") else str(col)}
                    for idx in balance.index:
                        stmt[idx] = balance.loc[idx, col]
                    statements.append(stmt)
        except Exception:
            pass

        return statements

    def get_cash_flow(self, symbol: str) -> List[Dict[str, Any]]:
        """Get cash flow statement data."""
        ticker = self.get_ticker(symbol)
        statements = []

        try:
            cashflow = ticker.quarterly_cashflow
            if cashflow is not None and not cashflow.empty:
                for col in cashflow.columns[:4]:
                    stmt = {"period": str(col.date()) if hasattr(col, "date") else str(col)}
                    for idx in cashflow.index:
                        stmt[idx] = cashflow.loc[idx, col]
                    statements.append(stmt)
        except Exception:
            pass

        return statements

    def get_major_holders(self, symbol: str) -> Dict[str, Any]:
        """Get major shareholders information."""
        ticker = self.get_ticker(symbol)

        holders = {
            "insider_percent": None,
            "institution_percent": None,
            "major_holders": [],
            "institutional_holders": [],
        }

        try:
            major = ticker.major_holders
            if major is not None and not major.empty:
                holders["insider_percent"] = major.loc[0, 0] if len(major) > 0 else None
                holders["institution_percent"] = major.loc[1, 0] if len(major) > 1 else None
        except Exception:
            pass

        try:
            institutional = ticker.institutional_holders
            if institutional is not None and not institutional.empty:
                for _, row in institutional.head(10).iterrows():
                    holders["institutional_holders"].append({
                        "holder": row.get("Holder", ""),
                        "shares": row.get("Shares", 0),
                        "value": row.get("Value", 0),
                        "percent": row.get("% Out", 0),
                    })
        except Exception:
            pass

        return holders

    @timed()
    def get_all_data(self, symbol: str) -> Dict[str, Any]:
        """
        Get all available data for a stock.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            Dictionary with all stock data.
        """
        return {
            "company_info": self.get_company_info(symbol),
            "financial_metrics": self.get_financial_metrics(symbol),
            "earnings": self.get_earnings_data(symbol),
            "income_statement": self.get_income_statement(symbol),
            "balance_sheet": self.get_balance_sheet(symbol),
            "cash_flow": self.get_cash_flow(symbol),
            "holders": self.get_major_holders(symbol),
        }

