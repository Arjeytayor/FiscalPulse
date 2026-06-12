"""
FiscalPulse - SEC 10-K Risk Analyzer
=====================================
Uses llama-4-maverick-17b to extract structured risk analysis
from Item 1A Risk Factors in 10-K filings.
"""

from typing import Dict, List
from config.settings import config
from src.nim.client import NIMClient
from src.analysis.sec_parser import SECParser


class TenKRiskAnalyzer:
    """
    Takes raw 10-K text, extracts the Risk Factors section,
    and runs llama-4-maverick-17b for analysis.
    """

    def __init__(self, client: NIMClient = None):
        self.client = client or NIMClient()
        # llama-4-maverick-17b: English-native, excellent instruction following
        self.model = config.MODEL_COMPLEX

    def analyze_risk_factors(self, filing_text: str) -> Dict:
        """
        Extract and analyze Risk Factors from a 10-K filing.
        """
        if not filing_text:
            return self._empty_result("No filing text provided.")

        # Step 1: Extract Risk Factors section
        parser = SECParser(filing_text)
        risk_text = parser.extract_risk_factors()
        clean_risk = parser.clean_risk_text(risk_text)

        if not clean_risk:
            return self._empty_result("Could not extract Risk Factors section.")

        # Step 2: Analyze focused excerpt (just first ~4000 chars for detail)
        focused_excerpt = clean_risk[:4000]
        return self._analyze_excerpt(focused_excerpt)

    def _analyze_excerpt(self, text: str) -> Dict:
        """Send focused excerpt to the AI for analysis."""
        prompt = self._build_prompt(text)

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a financial analyst specializing in SEC filing risk assessment. "
                    "Your job is to EXTRACT risk factors VERBATIM from the document. "
                    "Do NOT summarize or generalize. Use the EXACT language from the filing. "
                    "If the text says 'The Company's success depends on continuing to attract...' "
                    "then return that exact phrase, NOT 'Talent acquisition is a risk'."
                ),
            },
            {"role": "user", "content": prompt},
        ]

        try:
            result = self.client.structured(self.model, messages, temperature=0.05)
            # Validate we got real data, not template text
            if self._is_template_literal(result):
                print("  [AI returned template text, using fallback]")
                return self._fallback_result("AI returned template text")
            result["risk_summary"] = f"Identified {result.get('risk_count', 0)} risk factors."
            return result
        except Exception as e:
            print(f"  [NIM API error: {e}]")
            return self._fallback_result(str(e))

    def _build_prompt(self, text: str) -> str:
        """Build the user prompt for risk factor extraction."""
        return (
            "Below is an excerpt from a company's 10-K filing, Item 1A. Risk Factors.\n"
            "Read it carefully and EXTRACT the first 3-5 risk factors using the EXACT language from the document.\n"
            "Do NOT summarize into generic phrases like 'competition is intense'.\n"
            "Return ONLY a valid JSON object with these keys:\n"
            '  "top_risks": list of 3-5 verbatim risk strings from the text\n'
            '  "revenue_trend": "growing" | "stable" | "declining" | "mixed"\n'
            '  "legal_issues": short description of any legal/regulatory risks, or "None"\n'
            '  "health_score": integer from 1 (very risky) to 10 (low risk)\n'
            '  "risk_count": integer\n\n'
            "EXAMPLE (showing ONLY the expected format - use the real excerpt below):\n"
            '{\n'
            '  "top_risks": [\n'
            '    "Global economic and market conditions could materially adversely affect the Company.",\n'
            '    "The Company faces substantial competition in all markets.",\n'
            '    "The Company could be impacted by changes to laws and regulations, including those regarding privacy.",\n'
            '    "The Company depends on the performance of distributors and other resellers."\n'
            '  ],\n'
            '  "revenue_trend": "stable",\n'
            '  "legal_issues": "Antitrust claims in EU, patent litigation in US",\n'
            '  "health_score": 7,\n'
            '  "risk_count": 4\n'
            '}\n\n'
            "Now analyze this REAL excerpt and return ONLY the JSON (no markdown, no extra text):\n\n"
            + text
        )

    def _is_template_literal(self, result: Dict) -> bool:
        """Check if the model returned literal template text instead of real data."""
        risks = result.get("top_risks", [])
        if not risks:
            return True

        template_indicators = [
            "risk 1", "risk 2", "risk 3",
            "actual risk", "risk factor 1", "risk factor 2",
            "example risk",
        ]

        for risk in risks:
            risk_lower = str(risk).lower()
            for indicator in template_indicators:
                if indicator in risk_lower:
                    return True

        # Also check legal_issues for template text
        legal = result.get("legal_issues", "")
        if isinstance(legal, str) and "brief description" in legal.lower():
            return True

        return False

    def _empty_result(self, reason: str) -> Dict:
        """Return an empty result dict."""
        return {
            "risk_count": 0,
            "top_risks": [],
            "revenue_trend": "N/A",
            "legal_issues": "N/A",
            "health_score": 5,
            "risk_summary": reason
        }

    def _fallback_result(self, reason: str) -> Dict:
        """Return a fallback result when analysis fails."""
        return {
            "risk_count": 0,
            "top_risks": [],
            "revenue_trend": "unknown",
            "legal_issues": reason,
            "health_score": 5,
            "risk_summary": f"Analysis failed: {reason}. Using default values."
        }
