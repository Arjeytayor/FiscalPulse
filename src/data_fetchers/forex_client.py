"""
FiscalPulse - Forex Client
==========================
Fetches foreign exchange rates for major currency pairs.
Data source: Alpha Vantage (free tier: 5 requests/min)
"""

import requests
from typing import Dict, Optional
from datetime import datetime
import pandas as pd


class ForexClient:
    """Client for currency exchange rate data."""

    def __init__(self, api_key: str = None):
        if api_key is None:
            try:
                from config.settings import config
                api_key = config.ALPHA_VANTAGE_API_KEY
            except Exception:
                api_key = ""
        self.api_key = api_key
        self.base_url = "https://www.alphavantage.co/query"

    def get_exchange_rate(self, from_currency: str = "EUR", to_currency: str = "USD") -> Dict:
        """
        Fetch real-time exchange rate for a currency pair.
        Parameters
        ----------
        from_currency : str
            Currency to convert from (e.g. 'EUR').
        to_currency : str
            Currency to convert to (e.g. 'USD').
        Returns
        -------
        dict
            rate, last_refreshed, bid, ask.
        """
        params = {
            "function": "CURRENCY_EXCHANGE_RATE",
            "from_currency": from_currency,
            "to_currency": to_currency,
            "apikey": self.api_key,
        }
        try:
            resp = requests.get(self.base_url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            rate_data = data.get("Realtime Currency Exchange Rate", {})
            return {
                "pair": f"{from_currency}/{to_currency}",
                "rate": float(rate_data.get("5. Exchange Rate", 0)),
                "last_refreshed": rate_data.get("6. Last Refreshed", ""),
                "bid": float(rate_data.get("8. Bid Price", 0)),
                "ask": float(rate_data.get("9. Ask Price", 0)),
            }
        except Exception:
            return {"pair": f"{from_currency}/{to_currency}", "rate": 0}

    def get_daily_history(self, from_currency: str = "EUR", to_currency: str = "USD") -> Optional[pd.DataFrame]:
        """
        Fetch daily historical exchange rate data.
        Parameters
        ----------
        from_currency : str
            Currency to convert from.
        to_currency : str
            Currency to convert to.
        Returns
        -------
        pandas.DataFrame | None
            DataFrame with Date, Open, High, Low, Close columns.
        """
        params = {
            "function": "FX_DAILY",
            "from_symbol": from_currency,
            "to_symbol": to_currency,
            "apikey": self.api_key,
        }
        try:
            resp = requests.get(self.base_url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            time_series = data.get("Time Series FX (Daily)", {})
            if not time_series:
                return None

            df = pd.DataFrame.from_dict(time_series, orient="index")
            df.index = pd.to_datetime(df.index)
            df = df.sort_index()
            # Rename columns
            df.columns = [c.split(" ")[-1] for c in df.columns]
            for col in ["open", "high", "low", "close"]:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            return df
        except Exception:
            return None
