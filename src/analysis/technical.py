"""
FiscalPulse - Technical Analysis Engine
=======================================
Implements moving averages, RSI, MACD, and Bollinger Bands.
"""

import pandas as pd
import numpy as np


class TechnicalAnalyzer:
    """
    Computes common technical indicators from OHLCV price data.
    """

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    # ------------------------------------------------------------------ #
    # Indicators
    # ------------------------------------------------------------------ #
    def add_moving_averages(self, windows=(20, 50, 200)) -> "TechnicalAnalyzer":
        """Add simple moving averages for given window sizes."""
        for w in windows:
            self.df[f"SMA_{w}"] = self.df["Close"].rolling(window=w).mean()
        return self

    def add_rsi(self, period: int = 14) -> "TechnicalAnalyzer":
        """Relative Strength Index (RSI)."""
        delta = self.df["Close"].diff()
        gain = delta.where(delta > 0, 0).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        self.df["RSI"] = 100 - (100 / (1 + rs))
        return self

    def add_macd(self, fast: int = 12, slow: int = 26, signal: int = 9) -> "TechnicalAnalyzer":
        """Moving Average Convergence Divergence (MACD)."""
        ema_fast = self.df["Close"].ewm(span=fast).mean()
        ema_slow = self.df["Close"].ewm(span=slow).mean()
        self.df["MACD"] = ema_fast - ema_slow
        self.df["MACD_Signal"] = self.df["MACD"].ewm(span=signal).mean()
        self.df["MACD_Hist"] = self.df["MACD"] - self.df["MACD_Signal"]
        return self

    def add_bollinger(self, window: int = 20, num_std: float = 2.0) -> "TechnicalAnalyzer":
        """Bollinger Bands."""
        mid = self.df["Close"].rolling(window=window).mean()
        std = self.df["Close"].rolling(window=window).std()
        self.df["BB_Mid"] = mid
        self.df["BB_Upper"] = mid + (num_std * std)
        self.df["BB_Lower"] = mid - (num_std * std)
        return self

    # ------------------------------------------------------------------ #
    # Summary
    # ------------------------------------------------------------------ #
    def get_summary(self) -> dict:
        """Return the latest values for key indicators."""
        latest = self.df.iloc[-1]

        # Determine Bollinger Band position
        price = latest["Close"]
        bb_upper = latest.get("BB_Upper", np.nan)
        bb_lower = latest.get("BB_Lower", np.nan)
        if not pd.isna(bb_upper) and not pd.isna(bb_lower):
            if price > bb_upper:
                bb_pos = "Upper"
            elif price < bb_lower:
                bb_pos = "Lower"
            else:
                bb_pos = "Middle"
        else:
            bb_pos = "N/A"

        return {
            "price": round(price, 2),
            "sma_20": round(latest.get("SMA_20", np.nan), 2),
            "sma_50": round(latest.get("SMA_50", np.nan), 2),
            "rsi": round(latest.get("RSI", np.nan), 1),
            "macd": round(latest.get("MACD", np.nan), 3),
            "bb_position": bb_pos,
        }
