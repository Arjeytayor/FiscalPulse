"""
FiscalPulse - SEC Filing Parser
===============================
Extracts structured sections (especially Item 1A Risk Factors)
from raw 10-K filing text.
"""

import re
from typing import Optional, Dict, List


class SECParser:
    """
    Parser for SEC filing text documents.
    """

    # Known 10-K section headers (variations companies use)
    RISK_FACTORS_PATTERNS = [
        r"ITEM\s*1A\.?\s*RISK\s*FACTORS",
        r"ITEM\s*1A\s*\.\s*Risk\s*Factors",
        r"Item\s*1A\.\s*Risk\s*Factors",
    ]

    SECTION_END_PATTERNS = [
        r"ITEM\s*1B\.",
        r"ITEM\s*2\.",
        r"Item\s*1B\.",
        r"Item\s*2\.",
        r"ITEM\s*2\s*PROPERTIES",
        r"Item\s*2\s*Properties",
    ]

    def __init__(self, text: str):
        self.text = text

    def extract_risk_factors(self) -> str:
        """
        Extract the Item 1A Risk Factors section.
        """
        if not self.text:
            return ""

        # Try to find the start of Item 1A
        start_pos = self._find_section_start()
        if start_pos == -1:
            return ""

        # Find the end (next major section)
        end_pos = self._find_section_end(start_pos)

        return self.text[start_pos:end_pos].strip()

    def _find_section_start(self) -> int:
        """Find the starting position of Item 1A."""
        for pattern in self.RISK_FACTORS_PATTERNS:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.start()
        return -1

    def _find_section_end(self, start_pos: int) -> int:
        """Find where the Risk Factors section ends."""
        text_after = self.text[start_pos:]
        for pattern in self.SECTION_END_PATTERNS:
            match = re.search(pattern, text_after, re.IGNORECASE)
            if match:
                return start_pos + match.start()
        return len(self.text)

    def clean_risk_text(self, raw_text: str) -> str:
        """
        Clean up extracted risk text: remove HTML, extra whitespace,
        page numbers, etc.
        """
        # Remove HTML tags
        clean = re.sub(r'<[^>]+>', '', raw_text)
        # Remove page numbers (standalone numbers)
        clean = re.sub(r'\n\s*\d+\s*\n', '\n', clean)
        # Remove excessive whitespace
        clean = re.sub(r'\n{3,}', '\n\n', clean)
        # Remove standalone table-of-contents lines
        clean = re.sub(r'\n\s*(Table\s*of\s*Contents?|INDEX)\s*\n', '\n', clean, flags=re.IGNORECASE)
        return clean.strip()

    def chunk_text(self, text: str, max_chars: int = 14000, overlap: int = 2000) -> List[str]:
        """
        Split long text into overlapping chunks for LLM processing.
        """
        if len(text) <= max_chars:
            return [text]

        chunks = []
        start = 0
        while start < len(text):
            end = start + max_chars
            chunks.append(text[start:end])
            start = end - overlap

        return chunks
