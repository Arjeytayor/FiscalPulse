"""
FiscalPulse Configuration
=========================
Centralized settings for the entire application.
Reads from environment variables with sensible defaults.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load .env file when this module is imported
load_dotenv()


@dataclass
class Config:
    """Application configuration."""

    # ---- Free Data API Keys ----
    ALPHA_VANTAGE_API_KEY: str = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    FRED_API_KEY: str = os.getenv("FRED_API_KEY", "")
    NEWSAPI_KEY: str = os.getenv("NEWSAPI_KEY", "")

    # ---- Crypto / Other API Keys ----
    COINGECKO_API_KEY: str = os.getenv("COINGECKO_API_KEY", "")

    # ---- NVIDIA NIM API ----
    NIM_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NIM_API_KEY: str = os.getenv("NIM_API_KEY", "")

    # ---- Model Routing (working NVIDIA models) ----
    # Sentiment / bulk classification  -> fast & cheap
    MODEL_SENTIMENT_BULK: str = "meta/llama-3.1-8b-instruct"

    # Financial text deep-dives         -> finance-specialised
    MODEL_FINANCIAL_DEEP: str = "stockmark/stockmark-2-100b-instruct"

    # Structured JSON / extraction     -> great instruction following
    MODEL_STRUCTURED: str = "deepseek-ai/deepseek-v4-flash"

    # Complex reasoning / reports      -> largest, deepest reasoning
    MODEL_COMPLEX: str = "meta/llama-4-maverick-17b-128e-instruct"

    # Quick summaries / light tasks      -> mid-weight, reliable
    MODEL_SUMMARY: str = "meta/llama-3.3-70b-instruct"

    # Safety / fallback                  -> guard models
    MODEL_MINI: str = "nvidia/nemotron-mini-4b-instruct"

    # ---- Watchlist ----
    TICKERS: list = None

    # ---- Pipeline Settings ----
    NEWS_LOOKBACK_DAYS: int = 3
    MAX_ARTICLES_PER_TICKER: int = 10
    FILING_CHARS_MAX: int = 15000  # chars to send to LLM

    # ---- Asset Class Watchlists ----
    CRYPTO_TOP: list = None  # Top coins (fetched dynamically)
    CRYPTO_TRACK: list = None  # Specific coins to track
    FOREX_PAIRS: list = None  # Major forex pairs
    BOND_SERIES: list = None  # Treasury yield keys for FRED
    COMMODITIES: list = None  # Commodity names

    def __post_init__(self):
        if self.TICKERS is None:
            self.TICKERS = [
                "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA",
                "JPM", "JNJ", "V", "WMT", "PG", "UNH",
                "XOM", "MA", "META", "LLY", "AVGO", "HD",
            ]
        if self.CRYPTO_TRACK is None:
            self.CRYPTO_TRACK = [
                "bitcoin", "ethereum", "solana", "cardano",
                "ripple", "polkadot", "dogecoin", "chainlink",
            ]
        if self.FOREX_PAIRS is None:
            self.FOREX_PAIRS = [
                ("EUR", "USD"), ("GBP", "USD"), ("USD", "JPY"),
                ("USD", "CHF"), ("AUD", "USD"), ("USD", "CAD"),
            ]
        if self.BOND_SERIES is None:
            self.BOND_SERIES = [
                ("1M", "DGS1MO"), ("3M", "DGS3MO"), ("6M", "DGS6MO"),
                ("1Y", "DGS1"), ("2Y", "DGS2"), ("5Y", "DGS5"),
                ("10Y", "DGS10"), ("30Y", "DGS30"),
            ]
        if self.COMMODITIES is None:
            self.COMMODITIES = [
                "gold", "silver", "crude_oil", "natural_gas",
            ]


# Singleton instance
config = Config()
