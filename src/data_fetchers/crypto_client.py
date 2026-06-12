"""
FiscalPulse - CoinGecko Crypto Client
======================================
Fetches cryptocurrency prices, market data, and trends via CoinGecko API.
Free tier: No key required for basic calls, but rate-limited.
API docs: https://www.coingecko.com/en/api/documentation
"""

import requests
from typing import Dict, List, Optional
import pandas as pd


class CryptoClient:
    """Client for fetching cryptocurrency market data from CoinGecko."""

    BASE_URL = "https://api.coingecko.com/api/v3"

    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({
                "x-cg-api-key": api_key
            })

    # ------------------------------------------------------------------ #
    # Market Data
    # ------------------------------------------------------------------ #
    def get_top_coins(self, limit: int = 20, currency: str = "usd") -> List[Dict]:
        """
        Fetch top N cryptocurrencies sorted by market cap.
        Parameters
        ----------
        limit : int
            Number of coins to fetch (max 250 per free tier page).
        currency : str
            Fiat currency for price (e.g. 'usd', 'eur').
        Returns
        -------
        list[dict]
            Each dict has: id, symbol, name, current_price, market_cap,
            total_volume, price_change_24h, price_change_percentage_24h.
        """
        endpoint = f"{self.BASE_URL}/coins/markets"
        params = {
            "vs_currency": currency,
            "order": "market_cap_desc",
            "per_page": limit,
            "page": 1,
            "sparkline": "false",
            "price_change_percentage": "24h,7d,30d"
        }
        try:
            resp = self.session.get(endpoint, params=params, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except Exception:
            return []

    def get_coin_history(self, coin_id: str, days: int = 30, currency: str = "usd") -> Optional[pd.DataFrame]:
        """
        Fetch historical OHLC price data for a specific coin.
        Parameters
        ----------
        coin_id : str
            CoinGecko ID (e.g. 'bitcoin', 'ethereum').
        days : int
            Number of days of history.
        Returns
        -------
        pandas.DataFrame | None
            DataFrame with columns: timestamp, price, market_cap, volume.
        """
        endpoint = f"{self.BASE_URL}/coins/{coin_id}/market_chart"
        params = {"vs_currency": currency, "days": days}
        try:
            resp = self.session.get(endpoint, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            prices = data.get("prices", [])
            if not prices:
                return None
            df = pd.DataFrame(prices, columns=["timestamp", "price"])
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
            return df
        except Exception:
            return None

    def get_global_metrics(self) -> Dict:
        """
        Fetch global crypto market data.
        Returns
        -------
        dict
            Global market cap, 24h volume, market cap percentage, etc.
        """
        endpoint = f"{self.BASE_URL}/global"
        try:
            resp = self.session.get(endpoint, timeout=30)
            resp.raise_for_status()
            data = resp.json().get("data", {})
            # Simplify the nested dict
            return {
                "total_market_cap_usd": data.get("total_market_cap", {}).get("usd", 0),
                "total_volume_usd": data.get("total_volume", {}).get("usd", 0),
                "bitcoin_dominance": data.get("market_cap_percentage", {}).get("btc", 0),
                "active_cryptocurrencies": data.get("active_cryptocurrencies", 0),
                "upcoming_icos": data.get("upcoming_icos", 0),
            }
        except Exception:
            return {}

    # ------------------------------------------------------------------ #
    # Fear & Greed Index (Alternative.me)
    # ------------------------------------------------------------------ #
    def get_fear_and_greed_index(self) -> Dict:
        """
        Fetch the Crypto Fear & Greed Index.
        0 = Extreme Fear, 100 = Extreme Greed.
        Returns
        -------
        dict
            value, classification, timestamp.
        """
        url = "https://api.alternative.me/fng/"
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            item = data.get("data", [{}])[0]
            return {
                "value": int(item.get("value", 50)),
                "classification": item.get("value_classification", "Neutral"),
                "timestamp": item.get("timestamp", ""),
            }
        except Exception:
            return {"value": 50, "classification": "Neutral"}
