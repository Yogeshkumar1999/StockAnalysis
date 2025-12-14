"""News and sentiment data fetcher using NSE/BSE announcements."""
import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, List, Optional
import re

from utils.timing import timed


class NewsFetcher:
    """Service for fetching corporate announcements and news from NSE/BSE."""

    BASE_URL = "https://www.screener.in"

    def __init__(self):
        """Initialize the news fetcher."""
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
        })

    def _get_company_id(self, symbol: str) -> Optional[str]:
        """Get Screener.in company ID from symbol."""
        clean_symbol = symbol.replace(".NS", "").replace(".BO", "")
        url = f"{self.BASE_URL}/company/{clean_symbol}/"

        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")
                company_info = soup.find(id="company-info")
                if company_info:
                    return company_info.get("data-company-id")
        except requests.RequestException:
            pass
        return None

    @timed()
    def get_news(self, symbol: str, limit: int = 15) -> List[Dict[str, Any]]:
        """
        Get corporate announcements from BSE/NSE via Screener.in.

        Args:
            symbol: Stock ticker symbol.
            limit: Maximum number of announcements.

        Returns:
            List of corporate announcements.
        """
        announcements = []

        company_id = self._get_company_id(symbol)
        if not company_id:
            return announcements

        # Fetch both recent and important announcements
        announcements.extend(
            self._fetch_announcements(company_id, "recent", limit)
        )
        announcements.extend(
            self._fetch_announcements(company_id, "important", limit // 2)
        )

        # Remove duplicates based on link
        seen_links = set()
        unique_announcements = []
        for ann in announcements:
            if ann["link"] not in seen_links:
                seen_links.add(ann["link"])
                unique_announcements.append(ann)

        return unique_announcements[:limit]

    def _fetch_announcements(
        self, company_id: str, ann_type: str, limit: int
    ) -> List[Dict[str, Any]]:
        """Fetch announcements of a specific type."""
        announcements = []
        url = f"{self.BASE_URL}/announcements/{ann_type}/{company_id}/"

        try:
            response = self.session.get(url, timeout=10)
            if response.status_code != 200:
                return announcements

            soup = BeautifulSoup(response.text, "html.parser")
            items = soup.find_all("li", class_="overflow-wrap-anywhere")

            for item in items[:limit]:
                link_elem = item.find("a")
                if not link_elem:
                    continue

                title = self._extract_title(link_elem)
                date_text = self._extract_date(link_elem)

                announcements.append({
                    "title": title,
                    "publisher": "BSE/NSE",
                    "link": link_elem.get("href", ""),
                    "published": date_text,
                    "type": ann_type,
                    "category": self._categorize_announcement(title),
                })

        except requests.RequestException:
            pass

        return announcements

    def _extract_title(self, link_elem) -> str:
        """Extract clean title from link element."""
        # Get text content but exclude date spans
        title_parts = []
        for content in link_elem.children:
            if isinstance(content, str):
                text = content.strip()
                if text:
                    title_parts.append(text)

        title = " ".join(title_parts)
        # Clean up the title
        title = re.sub(r'\s+', ' ', title).strip()
        return title if title else link_elem.get_text(strip=True)[:100]

    def _extract_date(self, link_elem) -> str:
        """Extract date from announcement link."""
        date_elem = link_elem.find(class_=re.compile(r"ink-600|smaller"))
        if date_elem:
            return date_elem.get_text(strip=True)
        return ""

    def _categorize_announcement(self, title: str) -> str:
        """Categorize announcement based on title keywords."""
        title_lower = title.lower()

        categories = {
            "earnings": ["quarterly", "results", "earnings", "profit", "loss"],
            "dividend": ["dividend", "interim dividend", "final dividend"],
            "agm": ["agm", "annual general meeting", "egm", "meeting"],
            "board": ["board meeting", "board of directors"],
            "investor": ["analyst", "investor", "conference call", "concall"],
            "regulatory": ["regulation", "lodr", "sebi", "compliance"],
            "corporate_action": ["bonus", "split", "buyback", "rights issue"],
        }

        for category, keywords in categories.items():
            if any(kw in title_lower for kw in keywords):
                return category

        return "general"

    def get_sentiment_summary(
        self, announcements: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate sentiment summary from corporate announcements.

        Args:
            announcements: List of corporate announcements.

        Returns:
            Sentiment summary with category breakdown.
        """
        if not announcements:
            return {"sentiment": "neutral", "confidence": 0, "categories": {}}

        # Positive indicators in corporate announcements
        positive_keywords = [
            "dividend", "bonus", "profit", "growth", "record",
            "expansion", "acquisition", "partnership", "award",
            "approval", "successful", "increase"
        ]
        # Negative indicators
        negative_keywords = [
            "loss", "decline", "reduction", "penalty", "violation",
            "resignation", "delay", "concern", "default", "fraud"
        ]

        positive_count = 0
        negative_count = 0
        category_counts = {}

        for announcement in announcements:
            title = announcement.get("title", "").lower()
            category = announcement.get("category", "general")

            # Count categories
            category_counts[category] = category_counts.get(category, 0) + 1

            # Check sentiment
            for keyword in positive_keywords:
                if keyword in title:
                    positive_count += 1
                    break
            for keyword in negative_keywords:
                if keyword in title:
                    negative_count += 1
                    break

        total = positive_count + negative_count
        if total == 0:
            sentiment = "neutral"
            confidence = 0.5
        elif positive_count > negative_count:
            sentiment = "positive"
            confidence = positive_count / total
        elif negative_count > positive_count:
            sentiment = "negative"
            confidence = negative_count / total
        else:
            sentiment = "neutral"
            confidence = 0.5

        return {
            "sentiment": sentiment,
            "confidence": round(confidence, 2),
            "positive_count": positive_count,
            "negative_count": negative_count,
            "neutral_count": len(announcements) - total,
            "categories": category_counts,
            "total_announcements": len(announcements),
        }

