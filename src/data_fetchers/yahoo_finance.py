"""
FiscalPulse - Yahoo Finance Data Fetcher
==========================================
Wraps yfinance for price histories and fundamental screening.
"""

from typing import List, Optional
import pandas as pd
import yfinance as yf


class YahooFinanceClient:
    """Client for stock price and fundamental data."""

    def __init__(self):
        pass

    # ------------------------------------------------------------------ #
    # Price data
    # ------------------------------------------------------------------ #
    def get_price_history(self, ticker: str, period: str = "6mo") -> pd.DataFrame:
        """
        Fetch OHLCV history for a single ticker.
        Parameters
        ----------
        ticker : str
            Ticker symbol (e.g. 'AAPL').
        period : str
            yfinance period string (e.g. '1mo', '6mo', '1y').
        Returns
        -------
        pandas.DataFrame
            DataFrame with Open, High, Low, Close, Volume columns.
        """
        stock = yf.Ticker(ticker)
        return stock.history(period=period)

    # ------------------------------------------------------------------ #
    # Fundamentals
    # ------------------------------------------------------------------ #
    def get_fundamentals(self, ticker: str) -> dict:
        """
        Fetch key fundamental metrics.
        Returns
        -------
        dict
            Dict with metrics like pe_trailing, roe, debt_to_equity, etc.
        """
        stock = yf.Ticker(ticker)
        info = stock.info

        return {
            "ticker": ticker,
            "pe_trailing": info.get("trailingPE"),
            "pe_forward": info.get("forwardPE"),
            "pb_ratio": info.get("priceToBook"),
            "roe": info.get("returnOnEquity"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "profit_margin": info.get("profitMargins"),
            "revenue_growth": info.get("revenueGrowth"),
            "eps_growth": info.get("earningsGrowth"),
            "market_cap": info.get("marketCap"),
            "beta": info.get("beta"),
            "dividend_yield": info.get("dividendYield"),
            "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
            "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
            "price": info.get("currentPrice"),
        }

    # ------------------------------------------------------------------ #
    # Screening
    # ------------------------------------------------------------------ #
    def screen_stocks(
        self,
        tickers: List[str],
        *,
        max_pe: float = 25.0,
        min_roe: float = 0.12,
        min_profit_margin: float = 0.10,
    ) -> pd.DataFrame:
        """
        Screen a list of tickers by fundamental criteria.
        Parameters
        ----------
        tickers : list[str]
            List of ticker symbols.
        max_pe : float
            Maximum trailing P/E ratio.
        min_roe : float
            Minimum return on equity (as decimal, e.g. 0.12 = 12%).
        min_profit_margin : float
            Minimum profit margin (as decimal).
        Returns
        -------
        pandas.DataFrame
            Filtered and sorted DataFrame.
        """
        results = []
        for t in tickers:
            try:
                results.append(self.get_fundamentals(t))
            except Exception:  # noqa: BLE001
                continue

        df = pd.DataFrame(results)

        if df.empty:
            return df

        # Apply filters
        df = df[
            (df["pe_trailing"] < max_pe)
            & (df["roe"] > min_roe)
            & (df["profit_margin"] > min_profit_margin)
        ]

        return df.sort_values("pe_trailing")
