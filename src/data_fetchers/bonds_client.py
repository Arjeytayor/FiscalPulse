"""
FiscalPulse - Bonds & Fixed Income Client
=========================================
Fetches US Treasury yields, yield curve, credit spreads, and fixed income data.
Data source: FRED (Federal Reserve Economic Data) - free, no limit.
"""

import requests
from typing import Dict, Optional
from datetime import datetime, timedelta
import pandas as pd


class BondsClient:
    """Client for US Treasury and fixed income data via FRED."""

    BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

    def __init__(self, api_key: str = None):
        # Try to get from config if not passed
        if api_key is None:
            try:
                from config.settings import config
                api_key = config.FRED_API_KEY
            except Exception:
                api_key = ""
        self.api_key = api_key

    # ------------------------------------------------------------------ #
    # Treasury Yields
    # ------------------------------------------------------------------ #
    def get_treasury_yield(self, series: str, days: int = 365) -> pd.DataFrame:
        """
        Fetch a specific Treasury yield series.
        Parameters
        ----------
        series : str
            FRED series code (e.g. 'DGS10' for 10Y, 'DGS2' for 2Y, 'DGS30').
        days : int
            Days of history to fetch.
        Returns
        -------
        pandas.DataFrame
            DataFrame with Date and Value columns.
        """
        end = datetime.now().strftime("%Y-%m-%d")
        start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

        params = {
            "series_id": series,
            "api_key": self.api_key,
            "file_type": "json",
            "sort_order": "asc",
            "observation_start": start,
            "observation_end": end,
        }
        try:
            resp = requests.get(self.BASE_URL, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            observations = data.get("observations", [])
            df = pd.DataFrame(observations)
            if not df.empty:
                df["date"] = pd.to_datetime(df["date"])
                df["value"] = pd.to_numeric(df["value"], errors="coerce")
                return df[["date", "value"]].dropna()
            return pd.DataFrame()
        except Exception:
            return pd.DataFrame()

    def get_yield_curve_snapshot(self) -> Dict:
        """
        Get latest yields for key Treasury maturities.
        Returns
        -------
        dict
            1M, 3M, 6M, 1Y, 2Y, 5Y, 10Y, 30Y yields + spread analysis.
        """
        series_map = {
            "1M": "DGS1MO", "3M": "DGS3MO", "6M": "DGS6MO",
            "1Y": "DGS1", "2Y": "DGS2", "5Y": "DGS5",
            "10Y": "DGS10", "30Y": "DGS30"
        }
        result = {}
        for label, series in series_map.items():
            df = self.get_treasury_yield(series, days=7)
            if not df.empty:
                latest = df.iloc[-1]
                result[label] = latest["value"]
            else:
                result[label] = None

        # Yield curve analysis
        if result.get("10Y") and result.get("2Y"):
            result["curve_spread_10y2y"] = result["10Y"] - result["2Y"]
            result["curve_inverted"] = result["curve_spread_10y2y"] < 0

        return result

    def get_credit_spread(self) -> Dict:
        """
        Fetch BAA corporate bond spread (BAA - 10Y Treasury).
        High spread = bond market has credit concerns.
        Returns
        -------
        dict
            Latest BAA yield, 10Y Treasury, spread value.
        """
        try:
            baa_df = self.get_treasury_yield("BAMLC0A0CMEY", days=7)
            treas_df = self.get_treasury_yield("DGS10", days=7)

            baa = baa_df.iloc[-1]["value"] if not baa_df.empty else None
            treas = treas_df.iloc[-1]["value"] if not treas_df.empty else None

            if baa and treas:
                return {
                    "baa_yeild": baa,
                    "treasury_10y": treas,
                    "credit_spread": round(baa - treas, 2),
                }
        except Exception:
            pass
        return {}