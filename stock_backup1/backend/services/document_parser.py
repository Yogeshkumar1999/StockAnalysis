"""Document parser for extracting text from PDFs and presentations."""
import requests
import fitz  # PyMuPDF
from typing import Optional, Dict, Any
from io import BytesIO
import re

from utils.timing import timed


class DocumentParser:
    """Service for downloading and parsing investor documents."""

    MAX_PAGES = 30  # Limit pages to parse for performance
    MAX_TEXT_LENGTH = 50000  # Max characters to extract

    def __init__(self):
        """Initialize the document parser."""
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ),
        })

    @timed()
    def parse_pdf_from_url(self, url: str) -> Optional[str]:
        """
        Download and parse text from a PDF URL.

        Args:
            url: URL of the PDF document.

        Returns:
            Extracted text or None if parsing fails.
        """
        try:
            # Download the PDF
            response = self.session.get(url, timeout=30)
            if response.status_code != 200:
                return None

            # Check content type
            content_type = response.headers.get("content-type", "")
            if "pdf" not in content_type.lower() and not url.endswith(".pdf"):
                # Might be HTML or other format
                return None

            return self._extract_text_from_pdf(response.content)

        except requests.RequestException:
            return None
        except Exception:
            return None

    def _extract_text_from_pdf(self, pdf_content: bytes) -> Optional[str]:
        """Extract text from PDF bytes."""
        try:
            doc = fitz.open(stream=pdf_content, filetype="pdf")
            text_parts = []
            total_chars = 0

            for page_num in range(min(len(doc), self.MAX_PAGES)):
                page = doc[page_num]
                page_text = page.get_text()

                if page_text:
                    text_parts.append(page_text)
                    total_chars += len(page_text)

                    if total_chars >= self.MAX_TEXT_LENGTH:
                        break

            doc.close()

            full_text = "\n".join(text_parts)
            return self._clean_text(full_text)

        except Exception:
            return None

    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text."""
        if not text:
            return ""

        # Remove excessive whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text)

        # Remove common PDF artifacts
        text = re.sub(r'\x00', '', text)

        # Limit total length
        if len(text) > self.MAX_TEXT_LENGTH:
            text = text[:self.MAX_TEXT_LENGTH] + "..."

        return text.strip()

    def get_presentation_summary(
        self, url: str, max_chars: int = 15000
    ) -> Dict[str, Any]:
        """
        Get content from an investor presentation.

        Args:
            url: URL of the presentation PDF.
            max_chars: Maximum characters to return.

        Returns:
            Dictionary with extracted content and metadata.
        """
        text = self.parse_pdf_from_url(url)

        if not text:
            return {
                "success": False,
                "error": "Failed to parse document",
                "content": None,
            }

        return {
            "success": True,
            "content": text[:max_chars],
            "total_length": len(text),
            "source_url": url,
        }

