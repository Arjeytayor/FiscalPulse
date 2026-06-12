"""
FiscalPulse - NewsAPI Client
==============================
Fetches financial news headlines for sentiment analysis.
Free tier: 100 requests/day.
"""

from datetime import datetime, timedelta
from typing import List, Dict
import requests
from config.settings import config


class NewsAPIClient:
    """Client for NewsAPI.org financial headlines."""

    BASE_URL = "https://newsapi.org/v2/everything"

    def __init__(self, api_key: str = None):
        self.api_key = api_key or config.NEWSAPI_KEY

    def get_headlines(self, ticker: str, days: int = 3) -> List[Dict]:
        """
        Fetch headlines mentioning a given ticker.
        Parameters
        ----------
        ticker : str
            Ticker symbol (e.g. 'AAPL').
        days : int
            How many days back to look.
        Returns
        -------
        list[dict]
            Each dict has keys: 'ticker', 'title', 'source', 'publishedAt'.
        """
        if not self.api_key:
            # Graceful fallback: return empty so pipeline doesn't break
            return []

        end = datetime.now()
        start = end - timedelta(days=days)

        params = {
            "q": f"{ticker} stock",
            "from": start.strftime("%Y-%m-%d"),
            "to": end.strftime("%Y-%m-%d"),
            "sortBy": "relevancy",
            "language": "en",
            "apiKey": self.api_key,
        }

        try:
            resp = requests.get(self.BASE_URL, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            articles = data.get("articles", [])
            return [
                {
                    "ticker": ticker,
                    "title": a.get("title", ""),
                    "source": a.get("source", {}).get("name", ""),
                    "publishedAt": a.get("publishedAt", ""),
                }
                for a in articles
            ]
        except Exception:  # noqa: BLE001
            return []
