"""
FiscalPulse - SEC EDGAR Fetcher (v2 — Fixed HTML stripping)
=============================================================
Downloads 10-K filings and strips HTML before caching.
No API key required.
"""

import html as html_lib
import re
from pathlib import Path
from typing import Dict, List
import requests


class EDGARFetcher:
    """Client for fetching SEC filings via EDGAR."""

    SEC_BASE = "https://www.sec.gov"
    HEADERS = {
        "User-Agent": "FiscalPulse (contact@fiscalpulse.local)"
    }

    def __init__(self, cache_dir: str = "data/raw/sec_filings"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def get_latest_10k_text(self, ticker: str) -> str:
        """
        Get the *cleaned* text of the latest 10-K for a ticker.
        Returns empty string on failure.
        """
        filings = self._search_filings(ticker, "10-K", limit=1)
        if not filings:
            return ""

        filing = filings[0]
        # Use a sanitized cache key so we don't accidentally hit old bad data
        cache_key = f"{ticker}_10K_{filing['date']}_cleaned.txt"
        cache_path = self.cache_dir / cache_key

        if cache_path.exists():
            content = cache_path.read_text(encoding="utf-8", errors="ignore")
            if "<div" not in content and "<span" not in content:
                return content
            # Cached file is bad HTML, remove it
            cache_path.unlink()

        # Download raw filing
        raw_text = self._fetch_filing_text(filing["filing_href"])
        if not raw_text:
            return ""

        # Strip HTML / XBRL before caching
        text = self._strip_html(raw_text)
        cache_path.write_text(text, encoding="utf-8")
        return text

    # ------------------------------------------------------------------ #
    # Private helpers
    # ------------------------------------------------------------------ #
    def _search_filings(self, ticker: str, form: str, limit: int = 5) -> List[Dict]:
        """Query the EDGAR search CGI for a list of filings."""
        url = "https://www.sec.gov/cgi-bin/browse-edgar"
        params = {
            "action": "getcompany",
            "CIK": ticker,
            "type": form,
            "owner": "exclude",
            "count": str(limit),
            "output": "atom",
        }
        resp = requests.get(url, params=params, headers=self.HEADERS, timeout=30)
        resp.raise_for_status()
        return self._parse_atom(resp.text)[:limit]

    def _fetch_filing_text(self, index_href: str) -> str:
        """Download the actual submission text from the index page."""
        if not index_href:
            return ""

        # Strategy 1: Derive .txt directly from index URL
        m = re.search(r"(.+)-index\.html?", index_href)
        if m:
            txt_url = m.group(1) + ".txt"
            if not txt_url.startswith("http"):
                txt_url = "https://www.sec.gov" + txt_url
            try:
                resp = requests.get(txt_url, headers=self.HEADERS, timeout=60)
                if resp.status_code == 200:
                    return resp.text
            except Exception:
                pass

        # Strategy 2: Parse the index page
        try:
            resp = requests.get(index_href, headers=self.HEADERS, timeout=30)
            resp.raise_for_status()
        except Exception:
            return ""

        # Find any .txt link in the page
        for match in re.finditer(r'href="([^"]+)"', resp.text):
            href = match.group(1)
            if not href.lower().endswith(".txt"):
                continue
            if href.startswith("/"):
                href = self.SEC_BASE + href
            elif not href.startswith("http"):
                base = index_href.rsplit("/", 1)[0]
                href = f"{base}/{href}"

            try:
                resp = requests.get(href, headers=self.HEADERS, timeout=60)
                resp.raise_for_status()
                return resp.text
            except Exception:
                continue

        return ""

    @staticmethod
    def _strip_html(raw_text: str) -> str:
        """Remove HTML tags, XBRL markup, and normalize whitespace."""
        if not raw_text:
            return ""

        clean = raw_text

        # Remove embedded <style> blocks entirely
        clean = re.sub(r"<style[^>]*>.*?</style>", "", clean, flags=re.DOTALL | re.IGNORECASE)
        # Remove embedded <script> blocks entirely
        clean = re.sub(r"<script[^>]*>.*?</script>", "", clean, flags=re.DOTALL | re.IGNORECASE)
        # Remove inline stylesheets inside <!-- ... -->
        clean = re.sub(r"<!--.*?-->", "", clean, flags=re.DOTALL)

        # Decode HTML entities first (before removing tags)
        clean = html_lib.unescape(clean)

        # Remove ALL remaining HTML tags — use a more robust pattern
        clean = re.sub(r"<[^>]+>", " ", clean)

        # Collapse excessive whitespace
        clean = re.sub(r"[ \t]+", " ", clean)
        clean = re.sub(r"\n{3,}", "\n", clean)

        return clean.strip()

    # ------------------------------------------------------------------ #
    # Atom XML parsing
    # ------------------------------------------------------------------ #
    @staticmethod
    def _parse_atom(atom_xml: str) -> List[Dict]:
        import xml.etree.ElementTree as ET

        entries = []
        try:
            root = ET.fromstring(atom_xml)
        except ET.ParseError:
            return entries

        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            date = ""
            href_val = ""

            for cat in entry.findall("a:category", ns):
                term = cat.get("term", "")
                if term:
                    date = term

            link = entry.find("a:link", ns)
            if link is not None:
                h = link.get("href", "")
                if h:
                    href_val = h

            if href_val:
                entries.append({"date": date, "filing_href": href_val})

        return entries
