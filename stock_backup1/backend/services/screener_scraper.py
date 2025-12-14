"""Screener.in data scraper for Indian stocks."""
import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional, List
import re

from utils.timing import timed


class ScreenerScraper:
    """Scraper for Screener.in data (Indian stocks)."""

    BASE_URL = "https://www.screener.in"
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

    def __init__(self):
        """Initialize the scraper."""
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def _get_company_url(self, symbol: str) -> str:
        """Convert ticker symbol to Screener.in URL."""
        # Remove exchange suffix
        clean_symbol = symbol.replace(".NS", "").replace(".BO", "")
        return f"{self.BASE_URL}/company/{clean_symbol}/"

    def _make_request(self, url: str) -> Optional[BeautifulSoup]:
        """Make HTTP request and return parsed HTML."""
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException:
            pass
        return None

    @timed()
    def get_company_data(self, symbol: str) -> Dict[str, Any]:
        """
        Get comprehensive company data from Screener.in.

        Args:
            symbol: Stock ticker symbol (with or without .NS/.BO suffix).

        Returns:
            Dictionary with company data.
        """
        url = self._get_company_url(symbol)
        soup = self._make_request(url)

        if not soup:
            return {"error": "Failed to fetch data from Screener.in"}

        data = {
            "ratios": self._extract_ratios(soup),
            "pros": self._extract_pros(soup),
            "cons": self._extract_cons(soup),
            "peers": self._extract_peers(soup),
            "quarterly_results": self._extract_quarterly_results(soup),
            "shareholding": self._extract_shareholding(soup),
        }

        return data

    def _extract_ratios(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract key financial ratios."""
        ratios = {}

        try:
            # Find the top ratios section
            ratio_list = soup.find("ul", {"id": "top-ratios"})
            if ratio_list:
                for li in ratio_list.find_all("li"):
                    name_elem = li.find("span", {"class": "name"})
                    value_elem = li.find("span", {"class": "number"})
                    if name_elem and value_elem:
                        name = name_elem.text.strip()
                        value = value_elem.text.strip()
                        ratios[name] = value
        except Exception:
            pass

        return ratios

    def _extract_pros(self, soup: BeautifulSoup) -> List[str]:
        """Extract pros/strengths."""
        pros = []

        try:
            pros_section = soup.find("div", {"class": "pros"})
            if pros_section:
                for li in pros_section.find_all("li"):
                    pros.append(li.text.strip())
        except Exception:
            pass

        return pros

    def _extract_cons(self, soup: BeautifulSoup) -> List[str]:
        """Extract cons/weaknesses."""
        cons = []

        try:
            cons_section = soup.find("div", {"class": "cons"})
            if cons_section:
                for li in cons_section.find_all("li"):
                    cons.append(li.text.strip())
        except Exception:
            pass

        return cons

    def _extract_peers(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract peer comparison data from Screener.in."""
        peers = []

        try:
            # Get warehouse_id from company-info element (needed for peers API)
            company_info = soup.find(id="company-info")
            if not company_info:
                return peers

            warehouse_id = company_info.get("data-warehouse-id")
            if not warehouse_id:
                return peers

            # Fetch peers data via AJAX API endpoint
            peers_url = f"{self.BASE_URL}/api/company/{warehouse_id}/peers/"
            peers_response = self.session.get(peers_url, timeout=10)
            if peers_response.status_code != 200:
                return peers

            # Parse the peers HTML response
            peers_soup = BeautifulSoup(peers_response.text, "html.parser")
            peer_table = peers_soup.find("table")

            if not peer_table:
                return peers

            # Extract header columns to understand table structure
            header_row = peer_table.find("tr")
            if not header_row:
                return peers

            headers = []
            for th in header_row.find_all("th"):
                header_text = th.text.strip()
                # Clean up header text (remove units like Rs., %)
                header_text = re.sub(r'\s*(Rs\.?|%|Cr\.?)?\s*$', '', header_text)
                headers.append(header_text.lower().replace(" ", "_"))

            # Extract data rows from tbody (exclude footer in tfoot)
            tbody = peer_table.find("tbody")
            if tbody:
                data_rows = tbody.find_all("tr", {"data-row-company-id": True})
            else:
                data_rows = peer_table.find_all("tr", {"data-row-company-id": True})

            for row in data_rows[:10]:  # Get top 10 peers
                cols = row.find_all("td")
                if len(cols) < 3:
                    continue

                peer_data = {}

                # Extract company name (usually in second column with link)
                name_col = None
                for col in cols:
                    link = col.find("a")
                    if link and "/company/" in (link.get("href") or ""):
                        name_col = col
                        peer_data["name"] = link.text.strip()
                        peer_data["symbol"] = self._extract_symbol_from_link(
                            link.get("href", "")
                        )
                        break

                if not peer_data.get("name"):
                    continue

                # Map remaining columns based on position
                col_idx = 0
                for col in cols:
                    if col == name_col or col.text.strip().endswith("."):
                        continue  # Skip name column and S.No column

                    value = col.text.strip()
                    if col_idx < len(headers) - 2:  # Adjust for S.No and Name
                        key = self._get_peer_column_key(col_idx)
                        peer_data[key] = self._parse_numeric(value)
                        col_idx += 1

                peers.append(peer_data)

        except Exception:
            pass

        return peers

    def _extract_symbol_from_link(self, href: str) -> str:
        """Extract stock symbol from Screener company link."""
        # Link format: /company/SYMBOL/ or /company/SYMBOL/consolidated/
        match = re.search(r'/company/([A-Za-z0-9]+)/?', href, re.IGNORECASE)
        return match.group(1).upper() if match else ""

    def _get_peer_column_key(self, index: int) -> str:
        """Map column index to standardized key names."""
        column_map = {
            0: "cmp",
            1: "pe",
            2: "market_cap",
            3: "div_yield",
            4: "np_qtr",
            5: "qtr_profit_var",
            6: "sales_qtr",
            7: "qtr_sales_var",
            8: "roce",
        }
        return column_map.get(index, f"col_{index}")

    def _parse_numeric(self, value: str) -> Optional[float]:
        """Parse numeric value from string."""
        if not value or value == "-":
            return None
        try:
            # Remove commas and convert
            clean_value = value.replace(",", "").strip()
            return float(clean_value)
        except ValueError:
            return None

    def _extract_quarterly_results(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract quarterly results."""
        results = []

        try:
            # Find quarterly results section
            section = soup.find("section", {"id": "quarters"})
            if section:
                table = section.find("table")
                if table:
                    headers = [th.text.strip() for th in table.find_all("th")]
                    rows = table.find_all("tr")[1:6]  # Get key rows

                    for row in rows:
                        row_name = row.find("td")
                        if row_name:
                            name = row_name.text.strip()
                            values = [td.text.strip() for td in row.find_all("td")[1:]]
                            results.append({"metric": name, "values": values})
        except Exception:
            pass

        return results

    def _extract_shareholding(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract shareholding pattern."""
        shareholding = {}

        try:
            section = soup.find("section", {"id": "shareholding"})
            if section:
                table = section.find("table")
                if table:
                    rows = table.find_all("tr")[1:]
                    for row in rows:
                        cols = row.find_all("td")
                        if len(cols) >= 2:
                            category = cols[0].text.strip()
                            latest = cols[-1].text.strip()
                            shareholding[category] = latest
        except Exception:
            pass

        return shareholding

    @timed()
    def get_investor_documents(self, symbol: str) -> Dict[str, List[Dict[str, str]]]:
        """
        Get investor documents including presentations, annual reports, concalls.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            Dictionary with document types and their URLs.
        """
        url = self._get_company_url(symbol)
        soup = self._make_request(url)

        if not soup:
            return {}

        documents = {
            "presentations": [],
            "annual_reports": [],
            "concall_transcripts": [],
        }

        try:
            docs_section = soup.find("section", {"id": "documents"})
            if not docs_section:
                return documents

            # Find all document divs
            doc_divs = docs_section.find_all("div", class_="documents")

            for div in doc_divs:
                h3 = div.find("h3")
                if not h3:
                    continue

                section_title = h3.text.strip().lower()

                # Process based on section type
                if "concall" in section_title:
                    self._extract_concall_docs(div, documents)
                elif "annual" in section_title:
                    self._extract_annual_reports(div, documents)

        except Exception:
            pass

        return documents

    def _extract_concall_docs(
        self, div, documents: Dict[str, List]
    ) -> None:
        """Extract concall documents (PPT, transcripts)."""
        links = div.find_all("a")

        for link in links[:10]:
            href = link.get("href", "")
            text = link.get_text(strip=True).lower()

            if not href:
                continue

            doc_info = {"url": href, "title": link.get_text(strip=True)}

            if "ppt" in text or "presentation" in text.lower():
                documents["presentations"].append(doc_info)
            elif "transcript" in text:
                documents["concall_transcripts"].append(doc_info)

    def _extract_annual_reports(
        self, div, documents: Dict[str, List]
    ) -> None:
        """Extract annual report links."""
        links = div.find_all("a")

        for link in links[:5]:
            href = link.get("href", "")
            text = link.get_text(strip=True)

            if href and "financial year" in text.lower():
                documents["annual_reports"].append({
                    "url": href,
                    "title": text,
                })

    def get_latest_presentation_url(self, symbol: str) -> Optional[str]:
        """
        Get URL of the latest investor presentation.

        Args:
            symbol: Stock ticker symbol.

        Returns:
            URL of the latest presentation or None.
        """
        docs = self.get_investor_documents(symbol)
        presentations = docs.get("presentations", [])

        if presentations:
            return presentations[0].get("url")

        # Fallback: try to get latest concall transcript
        transcripts = docs.get("concall_transcripts", [])
        if transcripts:
            return transcripts[0].get("url")

        return None

    def search_company(self, query: str) -> List[Dict[str, str]]:
        """
        Search for companies on Screener.in.

        Args:
            query: Search query.

        Returns:
            List of matching companies.
        """
        results = []

        try:
            search_url = f"{self.BASE_URL}/api/company/search/?q={query}"
            response = self.session.get(search_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                for item in data[:10]:
                    results.append({
                        "name": item.get("name", ""),
                        "url": item.get("url", ""),
                    })
        except Exception:
            pass

        return results

