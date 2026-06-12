"""
FiscalPulse - Commodities Client
===============================
Fetches commodity prices (Gold, Oil, Silver) via Yahoo Finance.
"""

import yfinance as yf
import pandas as pd
from typing import Dict


class CommoditiesClient:
    """Client for commodity price data."""

    # Yahoo Finance tickers for major commodities
    COMMODITIES = {
        "gold": "GC=F",
        "silver": "SI=F",
        "crude_oil": "CL=F",
        "brent_oil": "BZ=F",
        "natural_gas": "NG=F",
        "copper": "HG=F",
        "wheat": "ZW=F",
        "corn": "ZC=F",
    }

    def get_price(self, commodity: str, period: str = "6mo") -> Dict:
        """
        Fetch current price and metrics for a commodity.
        Parameters
        ----------
        commodity : str
            One of: gold, silver, crude_oil, brent_oil, natural_gas, copper, wheat, corn.
        period : str
            Historical period (e.g. '1mo', '6mo', '1y').
        Returns
        -------
        dict
            Last close, 52W high/low, 20D SMA, YTD change.
        """
        ticker = self.COMMODITIES.get(commodity.lower())
        if not ticker:
            return {}

        try:
            asset = yf.Ticker(ticker)
            hist = asset.history(period=period)
            info = asset.info

            if hist.empty:
                return {}

            last_close = float(hist["Close"].iloc[-1])
            prev_close = float(hist["Close"].iloc[-2]) if len(hist) > 1 else last_close
            high_52w = info.get("fiftyTwoWeekHigh", 0)
            low_52w = info.get("fiftyTwoWeekLow", 0)
            sma_20 = hist["Close"].rolling(20).mean().iloc[-1]
            ytd_change = ((last_close - hist["Close"].iloc[0]) / hist["Close"].iloc[0]) * 100 if len(hist) > 1 else 0
            day_change = ((last_close - prev_close) / prev_close) * 100 if prev_close else 0

            return {
                "name": commodity.replace("_", " ").title(),
                "ticker": ticker,
                "last_price": round(last_close, 2),
                "day_change_percent": round(day_change, 2),
                "ytd_change_percent": round(ytd_change, 2),
                "sma_20": round(float(sma_20), 2),
                "high_52w": round(high_52w, 2),
                "low_52w": round(low_52w, 2),
                "volume": int(hist["Volume"].iloc[-1]) if "Volume" in hist.columns else 0,
            }
        except Exception:
            return {}

    def get_all_commodities(self) -> Dict:
        """Fetch snapshot for all tracked commodities."""
        results = {}
        for name in self.COMMODITIES:
            results[name] = self.get_price(name)
        return results
