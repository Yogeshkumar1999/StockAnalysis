"""Main report generator that orchestrates all sections."""
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
from flask_caching import Cache

from llm.factory import LLMFactory
from services.stock_data import StockDataService
from services.screener_scraper import ScreenerScraper
from services.news_fetcher import NewsFetcher
from services.ai_analyzer import AIAnalyzer
from services.document_parser import DocumentParser
from utils.timing import timed


class ReportGenerator:
    """Main report generator that orchestrates all sections."""

    def __init__(self, llm_factory: LLMFactory, cache: Cache):
        """Initialize the report generator."""
        self.llm_factory = llm_factory
        self.cache = cache
        self.stock_service = StockDataService()
        self.screener = ScreenerScraper()
        self.news_fetcher = NewsFetcher()
        self.ai_analyzer = AIAnalyzer(llm_factory)
        self.doc_parser = DocumentParser()

    @timed()
    async def generate(self, ticker: str, provider: str = None) -> Dict[str, Any]:
        """
        Generate a complete research report for a ticker.

        Args:
            ticker: Stock ticker symbol.
            provider: LLM provider to use.

        Returns:
            Complete research report as dictionary.
        """
        # Check cache first
        cache_key = f"report_{ticker}_{provider}"
        cached = self.cache.get(cache_key)
        # if cached:
        #     cached["from_cache"] = True
        #     return cached

        # Resolve ticker to proper format
        resolved_ticker = await asyncio.to_thread(
            self.stock_service.resolve_ticker, ticker
        )

        # Fetch all data in parallel - these are independent operations
        stock_data, screener_data, news_data, investor_docs = await asyncio.gather(
            self._fetch_stock_data_async(resolved_ticker),
            self._fetch_screener_data_async(resolved_ticker),
            self._fetch_news_data_async(resolved_ticker),
            self._fetch_investor_documents_async(resolved_ticker),
        )

        presentation_content = investor_docs.get("presentation")
        concall_transcripts = investor_docs.get("concall_transcripts", [])

        # Generate all report sections in parallel - these are independent
        (
            overview,
            pros_cons,
            competitors,
            earnings,
            presentation,
            concall_summary,
            forensics,
        ) = await asyncio.gather(
            self._generate_overview_async(
                stock_data, presentation_content, provider
            ),
            self._generate_pros_cons_async(stock_data, screener_data, provider),
            self._generate_competitors_async(stock_data, screener_data, provider),
            self._generate_earnings_async(stock_data, provider),
            self._generate_presentation_async(
                stock_data, presentation_content, provider
            ),
            self._generate_concall_summary_async(
                stock_data, concall_transcripts, provider
            ),
            self._generate_forensics_async(stock_data, screener_data, provider),
        )
        print(forensics)
        # Assemble the report
        report = {
            "meta": {
                "ticker": resolved_ticker,
                "generated_at": datetime.utcnow().isoformat(),
                "provider": provider or self.llm_factory.config.get(
                    "LLM_PROVIDER", "openai"
                ),
                "from_cache": False,
            },
            "company_info": stock_data.get("company_info", {}),
            "overview": overview,
            "pros_cons": pros_cons,
            "competitors": competitors,
            "earnings": earnings,
            "presentation": presentation,
            "concall_summary": concall_summary,
            "forensics": forensics,
            "financial_metrics": stock_data.get("financial_metrics", {}),
            "news": news_data,
        }

        # Cache the report
        self.cache.set(cache_key, report, timeout=3600)  # 1 hour

        return report

    # -------------------------------------------------------------------------
    # Async wrapper methods for data fetching
    # -------------------------------------------------------------------------
    @timed()
    async def _fetch_stock_data_async(self, ticker: str) -> Dict[str, Any]:
        """Async wrapper for fetching stock data."""
        return await asyncio.to_thread(self._fetch_stock_data, ticker)

    @timed()
    async def _fetch_screener_data_async(self, ticker: str) -> Dict[str, Any]:
        """Async wrapper for fetching screener data."""
        return await asyncio.to_thread(self._fetch_screener_data, ticker)

    @timed()
    async def _fetch_news_data_async(self, ticker: str) -> Dict[str, Any]:
        """Async wrapper for fetching news data."""
        return await asyncio.to_thread(self._fetch_news_data, ticker)

    @timed()
    async def _fetch_investor_documents_async(
        self, ticker: str, num_transcripts: int = 2
    ) -> Dict[str, Any]:
        """Async wrapper for fetching investor documents."""
        return await asyncio.to_thread(
            self._fetch_investor_documents, ticker, num_transcripts
        )

    # -------------------------------------------------------------------------
    # Async wrapper methods for report section generation
    # -------------------------------------------------------------------------
    @timed()
    async def _generate_overview_async(
        self,
        stock_data: Dict[str, Any],
        presentation_content: Optional[Dict[str, Any]],
        provider: str = None
    ) -> Dict[str, Any]:
        """Async wrapper for generating overview section."""
        return await asyncio.to_thread(
            self._generate_overview, stock_data, presentation_content, provider
        )

    @timed()
    async def _generate_pros_cons_async(
        self,
        stock_data: Dict[str, Any],
        screener_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Async wrapper for generating pros/cons section."""
        return await asyncio.to_thread(
            self._generate_pros_cons, stock_data, screener_data, provider
        )

    @timed()
    async def _generate_competitors_async(
        self,
        stock_data: Dict[str, Any],
        screener_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Async wrapper for generating competitors section."""
        return await asyncio.to_thread(
            self._generate_competitors, stock_data, screener_data, provider
        )

    @timed()
    async def _generate_earnings_async(
        self,
        stock_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Async wrapper for generating earnings section."""
        return await asyncio.to_thread(
            self._generate_earnings, stock_data, provider
        )

    @timed()
    async def _generate_presentation_async(
        self,
        stock_data: Dict[str, Any],
        presentation_content: Optional[Dict[str, Any]],
        provider: str = None
    ) -> Dict[str, Any]:
        """Async wrapper for generating presentation section."""
        return await asyncio.to_thread(
            self._generate_presentation, stock_data, presentation_content, provider
        )

    @timed()
    async def _generate_concall_summary_async(
        self,
        stock_data: Dict[str, Any],
        concall_transcripts: List[Dict[str, Any]],
        provider: str = None
    ) -> Dict[str, Any]:
        """Async wrapper for generating concall summary section."""
        return await asyncio.to_thread(
            self._generate_concall_summary, stock_data, concall_transcripts, provider
        )

    @timed()
    async def _generate_forensics_async(
        self,
        stock_data: Dict[str, Any],
        screener_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Async wrapper for generating forensics section."""
        return await asyncio.to_thread(
            self._generate_forensics, stock_data, screener_data, provider
        )

    def _fetch_stock_data(self, ticker: str) -> Dict[str, Any]:
        """Fetch stock data from yfinance."""
        try:
            return self.stock_service.get_all_data(ticker)
        except Exception as e:
            return {"error": str(e)}

    def _fetch_screener_data(self, ticker: str) -> Dict[str, Any]:
        """Fetch data from Screener.in for Indian stocks."""
        if not any(ticker.endswith(suffix) for suffix in [".NS", ".BO"]):
            return {}

        try:
            return self.screener.get_company_data(ticker)
        except Exception:
            return {}

    def _fetch_news_data(self, ticker: str) -> Dict[str, Any]:
        """Fetch news data."""
        try:
            news = self.news_fetcher.get_news(ticker)
            sentiment = self.news_fetcher.get_sentiment_summary(news)
            return {"articles": news, "sentiment": sentiment}
        except Exception:
            return {"articles": [], "sentiment": {}}

    def _fetch_investor_documents(
        self, ticker: str, num_transcripts: int = 2
    ) -> Dict[str, Any]:
        """
        Fetch and parse all investor documents in a single API call.

        Args:
            ticker: Stock ticker symbol.
            num_transcripts: Number of concall transcripts to fetch.

        Returns:
            Dictionary with presentation and concall_transcripts.
        """
        result = {
            "presentation": None,
            "concall_transcripts": [],
        }

        # Only fetch for Indian stocks
        if not any(ticker.endswith(suffix) for suffix in [".NS", ".BO"]):
            return result

        try:
            # Single API call to get all investor documents
            docs = self.screener.get_investor_documents(ticker)

            presentations = docs.get("presentations", [])
            transcript_docs = docs.get("concall_transcripts", [])

            # Parse latest presentation (or first transcript as fallback)
            presentation_url = None
            presentation_type = None

            if presentations:
                presentation_url = presentations[0].get("url")
                presentation_type = "presentation"

            if presentation_url:
                pres_result = self.doc_parser.parse_pdf_from_url(presentation_url)
                if pres_result:
                    result["presentation"] = {
                        "success": True,
                        "content": pres_result,
                        "document_type": presentation_type,
                        "source_url": presentation_url,
                    }

            # Parse concall transcripts
            if transcript_docs:
                for doc in transcript_docs[:num_transcripts]:
                    doc_url = doc.get("url")
                    if not doc_url:
                        continue

                    content = self.doc_parser.parse_pdf_from_url(doc_url)
                    if content:
                        result["concall_transcripts"].append({
                            "content": content,
                            "title": doc.get("title", ""),
                            "url": doc_url,
                            "quarter": self._extract_quarter_from_title(
                                doc.get("title", "")
                            ),
                        })

        except Exception:
            pass

        return result

    def _extract_quarter_from_title(self, title: str) -> str:
        """Extract quarter info from document title."""
        import re
        # Try to extract Q1/Q2/Q3/Q4 and year
        match = re.search(r'Q([1-4])\s*(?:FY)?(\d{2,4})?', title, re.IGNORECASE)
        if match:
            quarter = f"Q{match.group(1)}"
            if match.group(2):
                year = match.group(2)
                if len(year) == 2:
                    year = f"20{year}"
                quarter = f"{quarter} FY{year[-2:]}"
            return quarter
        return "Recent"

    def _generate_overview(
        self,
        stock_data: Dict[str, Any],
        presentation_content: Optional[Dict[str, Any]] = None,
        provider: str = None
    ) -> Dict[str, Any]:
        """
        Generate company overview section using presentation data if available.

        Args:
            stock_data: Stock data from yfinance.
            presentation_content: Parsed presentation/transcript content.
            provider: LLM provider to use.

        Returns:
            Overview section dictionary.
        """
        company_info = stock_data.get("company_info", {})
        overview_text = ""
        source = "basic"

        # Try to generate overview from presentation content first
        if presentation_content and presentation_content.get("content"):
            try:
                overview_text = self.ai_analyzer.analyze_company_from_presentation(
                    company_info,
                    presentation_content.get("content", ""),
                    provider
                )
                source = presentation_content.get("document_type", "presentation")
            except Exception:
                overview_text = ""

        # Fallback to basic description if presentation analysis fails
        if not overview_text:
            description = company_info.get("description", "")
            if description:
                overview_text = description
                source = "yfinance"
            else:
                try:
                    overview_text = self.ai_analyzer.analyze_company_overview(
                        company_info, provider
                    )
                    source = "ai_generated"
                except Exception as e:
                    overview_text = f"Overview generation failed: {e}"
                    source = "error"

        return {
            "business_description": overview_text,
            "sector": company_info.get("sector", ""),
            "industry": company_info.get("industry", ""),
            "employees": company_info.get("employees"),
            "country": company_info.get("country", ""),
            "website": company_info.get("website", ""),
            "source": source,
        }

    def _generate_pros_cons(
        self,
        stock_data: Dict[str, Any],
        screener_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Generate pros and cons section."""
        # First try to use Screener.in data
        pros = screener_data.get("pros", [])
        cons = screener_data.get("cons", [])

        # If not enough data, use AI to generate
        if len(pros) < 3 or len(cons) < 3:
            try:
                ai_analysis = self.ai_analyzer.analyze_pros_cons(
                    stock_data, screener_data, provider
                )
                if ai_analysis.get("pros"):
                    pros = ai_analysis["pros"]
                if ai_analysis.get("cons"):
                    cons = ai_analysis["cons"]
            except Exception:
                pass

        return {"pros": pros[:6], "cons": cons[:6]}

    def _generate_competitors(
        self,
        stock_data: Dict[str, Any],
        screener_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Generate competitor analysis section."""
        company_info = stock_data.get("company_info", {})
        peers = screener_data.get("peers", [])

        # Validate peer data - check names exist and look like company names
        invalid_names = [
            "sales", "expenses", "operating", "profit", "opm",
            "income", "interest", "depreciation", "tax", "net", "eps"
        ]

        def is_valid_peer(peer):
            name = peer.get("name", "").lower()
            if not name or len(name) < 2:
                return False
            return not any(inv in name for inv in invalid_names)

        valid_peers = [p for p in peers if is_valid_peer(p)]

        # If no valid peers, generate using AI
        if len(valid_peers) < 2:
            try:
                ai_peers = self.ai_analyzer.generate_peer_names(
                    company_info, num_peers=6, provider=provider
                )
                if ai_peers:
                    peers = ai_peers
                else:
                    peers = valid_peers
            except Exception:
                peers = valid_peers
        else:
            peers = valid_peers

        try:
            analysis = self.ai_analyzer.analyze_competitors(
                company_info, peers, provider
            )
        except Exception as e:
            analysis = f"Competitor analysis failed: {e}"

        return {"peers": peers[:6], "analysis": analysis}

    def _generate_earnings(
        self,
        stock_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Generate earnings analysis section."""
        earnings_data = stock_data.get("earnings", {})

        try:
            analysis = self.ai_analyzer.analyze_earnings(earnings_data, provider)
        except Exception as e:
            analysis = f"Earnings analysis failed: {e}"

        return {
            "quarterly_earnings": earnings_data.get("quarterly_earnings", []),
            "earnings_history": earnings_data.get("earnings_history", []),
            "recommendations": earnings_data.get("recommendations", []),
            "analysis": analysis,
        }

    def _generate_presentation(
        self,
        stock_data: Dict[str, Any],
        presentation_content: Optional[Dict[str, Any]] = None,
        provider: str = None
    ) -> Dict[str, Any]:
        """
        Generate investor presentation highlights section.

        Args:
            stock_data: Stock data from yfinance.
            presentation_content: Parsed presentation/transcript content.
            provider: LLM provider to use.

        Returns:
            Presentation highlights section dictionary.
        """
        company_info = stock_data.get("company_info", {})
        has_actual_content = bool(
            presentation_content and presentation_content.get("content")
        )

        try:
            if has_actual_content:
                highlights = self.ai_analyzer.analyze_presentation_highlights(
                    company_info,
                    presentation_content.get("content", ""),
                    provider
                )
                note = (
                    f"Based on actual investor {presentation_content.get('document_type', 'presentation')}"
                )
                source_url = presentation_content.get("source_url", "")
            else:
                highlights = self.ai_analyzer.generate_presentation_highlights(
                    company_info, provider
                )
                note = "Based on available data (actual IR presentation not fetched)"
                source_url = ""

        except Exception as e:
            highlights = f"Presentation highlights failed: {e}"
            note = "Error generating highlights"
            source_url = ""

        return {
            "note": note,
            "highlights": highlights,
            "has_actual_content": has_actual_content,
            "source_url": source_url,
        }

    def _generate_forensics(
        self,
        stock_data: Dict[str, Any],
        screener_data: Dict[str, Any],
        provider: str = None
    ) -> Dict[str, Any]:
        """Generate forensics analysis section."""
        shareholding = screener_data.get("shareholding", {})

        try:
            analysis = self.ai_analyzer.analyze_forensics(
                stock_data, shareholding, provider
            )
        except Exception as e:
            analysis = {"error": str(e), "risk_rating": "Unknown"}

        # Add shareholding data
        analysis["shareholding"] = shareholding

        return analysis

    def _generate_concall_summary(
        self,
        stock_data: Dict[str, Any],
        concall_transcripts: List[Dict[str, Any]],
        provider: str = None
    ) -> Dict[str, Any]:
        """
        Generate concall summary comparing last 2 earnings calls.

        Analyzes:
        - What management promised in the previous call
        - Whether those promises were achieved in the latest call
        - Key highlights from both calls

        Args:
            stock_data: Stock data from yfinance.
            concall_transcripts: List of parsed transcript contents.
            provider: LLM provider to use.

        Returns:
            Concall summary section dictionary.
        """
        company_info = stock_data.get("company_info", {})

        if not concall_transcripts:
            return {
                "available": False,
                "note": "No concall transcripts available",
                "summary": None,
            }

        if len(concall_transcripts) == 1:
            # Only one transcript available - just summarize it
            try:
                summary = self.ai_analyzer.analyze_single_concall(
                    company_info,
                    concall_transcripts[0].get("content", ""),
                    concall_transcripts[0].get("quarter", "Recent"),
                    provider
                )
            except Exception as e:
                summary = f"Concall analysis failed: {e}"

            return {
                "available": True,
                "num_transcripts": 1,
                "latest_quarter": concall_transcripts[0].get("quarter", "Recent"),
                "summary": summary,
                "comparison": None,
                "source_urls": [concall_transcripts[0].get("url", "")],
            }

        # Two or more transcripts - compare them
        latest = concall_transcripts[0]
        previous = concall_transcripts[1]

        try:
            comparison = self.ai_analyzer.analyze_concall_comparison(
                company_info,
                latest.get("content", ""),
                latest.get("quarter", "Latest"),
                previous.get("content", ""),
                previous.get("quarter", "Previous"),
                provider
            )
        except Exception as e:
            comparison = f"Concall comparison failed: {e}"

        return {
            "available": True,
            "num_transcripts": len(concall_transcripts),
            "latest_quarter": latest.get("quarter", "Latest"),
            "previous_quarter": previous.get("quarter", "Previous"),
            "comparison": comparison,
            "source_urls": [
                latest.get("url", ""),
                previous.get("url", ""),
            ],
        }

