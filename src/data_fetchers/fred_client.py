"""
FiscalPulse - FRED Data Client
==============================
Fetches macroeconomic indicators from the Federal Reserve Economic Data (FRED).
"""

from typing import Optional
import requests
from config.settings import config


class FREDClient:
    """Client for FRED API macro data."""

    BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

    def __init__(self, api_key: str = None):
        self.api_key = api_key or config.FRED_API_KEY

    def get_latest(self, series_id: str) -> Optional[float]:
        """
        Fetch the most recent observation for a FRED series.
        Parameters
        ----------
        series_id : str
            e.g. 'GDP', 'CPIAUCSL', 'FEDFUNDS'.
        Returns
        -------
        float or None
        """
        if not self.api_key:
            return None

        params = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
            "sort_order": "desc",
            "limit": 1,
        }

        try:
            resp = requests.get(self.BASE_URL, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            observations = data.get("observations", [])
            if observations:
                value = observations[0].get("value")
                return float(value) if value is not None else None
        except Exception:  # noqa: BLE001
            pass
        return None
