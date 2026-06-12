"""
FiscalPulse - 10-K / Report QA Module
========================================
Deep-dive financial document analysis using the stockmark NIM model.
"""

from typing import List, Dict
from config.settings import config
from src.nim.client import NIMClient


class ReportQA:
    """
    Summarises risk factors and answers questions against SEC filings.
    """

    def __init__(self, client: NIMClient = None):
        self.client = client or NIMClient()
        self.model = config.MODEL_FINANCIAL_DEEP

    def summarize_risks(self, filing_text: str) -> Dict:
        """
        Extract top risk factors from a 10-K.
        Parameters
        ----------
        filing_text : str
            Raw text of the 10-K filing.
        Returns
        -------
        dict
            Structured risk summary (JSON).
        """
        truncated = filing_text[: config.FILING_CHARS_MAX]

        prompt = (
            "Analyse the following SEC 10-K excerpt and return ONLY JSON.\n"
            "JSON format:\n"
            '{"risk_factors": [...], "revenue_trend": "...", '
            '"legal_issues": "...", "health_score": 7}\n\n'
            f"TEXT:\n{truncated}"
        )

        messages = [
            {
                "role": "system",
                "content": "You are a senior financial analyst specialising in SEC filings.",
            },
            {"role": "user", "content": prompt},
        ]

        return self.client.structured(self.model, messages, temperature=0.2)

    def ask_question(self, filing_text: str, question: str) -> str:
        """
        Answer a specific question based on the provided filing text.
        """
        truncated = filing_text[: config.FILING_CHARS_MAX]

        prompt = (
            f"Question: {question}\n\n"
            "Answer based ONLY on the provided filing text below.\n\n"
            f"TEXT:\n{truncated}"
        )

        messages = [
            {"role": "system", "content": "You are a helpful financial research assistant."},
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(self.model, messages, temperature=0.3)
