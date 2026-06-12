"""
FiscalPulse - Sentiment Analysis Module
=======================================
Uses NVIDIA NIM to classify sentiment of financial news headlines.
"""

from typing import List, Dict
from collections import defaultdict
from config.settings import config
from src.nim.client import NIMClient


class SentimentAnalyzer:
    """
    High-throughput sentiment scorer for financial headlines.
    Uses a lightweight NIM model for bulk batches.
    """

    def __init__(self, client: NIMClient = None):
        self.client = client or NIMClient()
        self.model = config.MODEL_SENTIMENT_BULK

    def analyze_headlines(self, headlines: List[Dict]) -> Dict[str, Dict]:
        """
        Parameters
        ----------
        headlines : list[dict]
            Each dict must contain keys 'ticker' and 'title'.

        Returns
        -------
        dict
            Mapping {ticker: {average_sentiment, article_count, ...}}
        """
        if not headlines:
            return {}

        # Group by ticker
        grouped: Dict[str, List[str]] = defaultdict(list)
        for h in headlines:
            grouped[h["ticker"]].append(h["title"])

        results = {}
        for ticker, titles in grouped.items():
            results[ticker] = self._batch_score(titles)
        return results

    def _batch_score(self, titles: List[str]) -> Dict:
        """Score a list of headlines for one ticker."""
        # Build a numbered list for the prompt
        title_block = "\n".join(f"{i+1}. {t}" for i, t in enumerate(titles))

        prompt = (
            "Rate the sentiment of each financial headline toward the company.\n"
            "Output ONLY valid JSON in this exact format:\n"
            '{"results": ['
            '  {"headline": "...", "sentiment": 0.25, "reason": "short reason"},'
            " ]}\n\n"
            f"Headlines:\n{title_block}"
        )

        messages = [
            {
                "role": "system",
                "content": "You are a financial sentiment analyst. "
                           "Sentiment ranges from -1 (very negative) to +1 (very positive).",
            },
            {"role": "user", "content": prompt},
        ]

        try:
            data = self.client.structured(self.model, messages)
            results = data.get("results", [])
        except Exception:
            # Fail gracefully: return neutral scores
            results = [{"headline": t, "sentiment": 0.0, "reason": "fallback"} for t in titles]

        # Aggregate
        scores = [r.get("sentiment", 0.0) for r in results if isinstance(r.get("sentiment"), (int, float))]
        avg = sum(scores) / len(scores) if scores else 0.0

        return {
            "average_sentiment": round(avg, 3),
            "article_count": len(titles),
            "positive_count": sum(1 for s in scores if s > 0.2),
            "negative_count": sum(1 for s in scores if s < -0.2),
            "articles": results,
        }
