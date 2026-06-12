"""
FiscalPulse - Daily Report Pipeline
===================================
Orchestrates sentiment, fundamentals, technicals, and 10-K analysis
into a single report.
"""

from typing import List, Dict
import pandas as pd
from datetime import datetime

from config.settings import config
from src.data_fetchers.yahoo_finance import YahooFinanceClient
from src.data_fetchers.newsapi_client import NewsAPIClient
from src.data_fetchers.sec_edgar import EDGARFetcher
from src.data_fetchers.crypto_client import CryptoClient
from src.data_fetchers.bonds_client import BondsClient
from src.data_fetchers.forex_client import ForexClient
from src.data_fetchers.commodities_client import CommoditiesClient
from src.nim.sentiment import SentimentAnalyzer
from src.nim.report_qa import ReportQA
from src.nim.sec_analysis import TenKRiskAnalyzer
from src.analysis.technical import TechnicalAnalyzer


class DailyReportPipeline:
    """
    End-to-end pipeline that fetches data, runs analysis,
    and produces a unified daily report.
    """

    def __init__(self):
        self.yahoo = YahooFinanceClient()
        self.news = NewsAPIClient()
        self.sec = EDGARFetcher()
        self.sentiment = SentimentAnalyzer()
        self.risk_analyzer = TenKRiskAnalyzer()
        self.crypto = CryptoClient(api_key=config.COINGECKO_API_KEY)
        self.bonds = BondsClient(api_key=config.FRED_API_KEY)
        self.forex = ForexClient(api_key=config.ALPHA_VANTAGE_API_KEY)
        self.commodities = CommoditiesClient()

    def run(self, tickers: List[str] = None) -> Dict:
        tickers = tickers or config.TICKERS
        report = {
            "date": datetime.now().isoformat(),
            "stocks": {},
            "crypto": {},
            "bonds": {},
            "forex": {},
            "commodities": {},
            "top_opportunities": [],
        }

        for ticker in tickers:
            print(f"[Pipeline] Processing {ticker}...")

            # 1. Fundamentals
            try:
                fundamentals = self.yahoo.get_fundamentals(ticker)
            except Exception:
                fundamentals = {}

            # 2. Technicals
            try:
                price_df = self.yahoo.get_price_history(ticker)
                tech = TechnicalAnalyzer(price_df)
                tech.add_moving_averages([20, 50]).add_rsi().add_macd().add_bollinger()
                technical = tech.get_summary()
            except Exception:
                technical = {}

            # 3. Sentiment
            try:
                headlines = self.news.get_headlines(ticker, days=config.NEWS_LOOKBACK_DAYS)
                headlines = headlines[: config.MAX_ARTICLES_PER_TICKER]
                sentiment_data = self.sentiment.analyze_headlines(headlines)
                sentiment = sentiment_data.get(ticker, {})
            except Exception:
                sentiment = {}

            # 4. 10-K Risk Analysis
            try:
                filing_text = self.sec.get_latest_10k_text(ticker)
                risk_analysis = self.risk_analyzer.analyze_risk_factors(filing_text)
            except Exception:
                risk_analysis = {
                    "risk_count": 0,
                    "top_risks": [],
                    "revenue_trend": "N/A",
                    "legal_issues": "N/A",
                    "health_score": 5,
                    "risk_summary": "Unable to analyze 10-K.",
                }

            report["stocks"][ticker] = {
                "fundamentals": fundamentals,
                "technical": technical,
                "sentiment": sentiment,
                "risk_analysis": risk_analysis,
            }

        # 5. Crypto Data
        print("[Pipeline] Fetching crypto data...")
        try:
            crypto_coins = self.crypto.get_top_coins(limit=20)
            global_metrics = self.crypto.get_global_metrics()
            fear_greed = self.crypto.get_fear_and_greed_index()
            report["crypto"] = {
                "top_coins": crypto_coins,
                "global_market_cap": global_metrics.get("total_market_cap_usd", 0),
                "total_volume": global_metrics.get("total_volume_usd", 0),
                "bitcoin_dominance": global_metrics.get("bitcoin_dominance", 0),
                "fear_greed": fear_greed,
            }
        except Exception:
            report["crypto"] = {}

        # 6. Bonds Data
        print("[Pipeline] Fetching bonds data...")
        try:
            yield_curve = self.bonds.get_yield_curve_snapshot()
            credit_spread = self.bonds.get_credit_spread()
            report["bonds"] = {
                "yield_curve": {label: yield_curve.get(label) for label, _ in config.BOND_SERIES},
                "curve_spread_10y2y": yield_curve.get("curve_spread_10y2y"),
                "curve_inverted": yield_curve.get("curve_inverted", False),
                "credit_spread": credit_spread,
            }
        except Exception:
            report["bonds"] = {}

        # 7. Forex Data
        print("[Pipeline] Fetching forex data...")
        try:
            forex_rates = {}
            for base, quote in config.FOREX_PAIRS:
                fx_data = self.forex.get_exchange_rate(base, quote)
                if fx_data and fx_data.get("rate"):
                    forex_rates[fx_data["pair"]] = fx_data
            report["forex"] = forex_rates
        except Exception:
            report["forex"] = {}

        # 8. Commodities Data
        print("[Pipeline] Fetching commodities data...")
        try:
            report["commodities"] = self.commodities.get_all_commodities()
        except Exception:
            report["commodities"] = {}

        # 9. Rank opportunities
        report["top_opportunities"] = self._rank_opportunities(report)
        return report

    def _rank_opportunities(self, report: Dict) -> List[Dict]:
        stocks_data = report.get("stocks", {})
        scores = []

        # Stock scoring (existing logic)
        for ticker, data in stocks_data.items():
            score = 0.0

            # Sentiment boost
            sent = data.get("sentiment", {}).get("average_sentiment", 0.0)
            score += sent * 2.0

            # RSI range bonus
            rsi = data["technical"].get("rsi", 50.0)
            if not pd.isna(rsi) and 30.0 < rsi < 70.0:
                score += 1.0

            # Low PE bonus
            pe = data["fundamentals"].get("pe_trailing", None)
            if pe is not None and pe > 0 and pe < 20.0:
                score += 1.0

            # 10-K health score bonus
            health = data.get("risk_analysis", {}).get("health_score", 5)
            if isinstance(health, (int, float)):
                score += (health - 5) / 5.0  # normalize to small bonus

            scores.append({"ticker": ticker, "score": round(score, 2), "type": "stock"})

        # Crypto scoring
        crypto_data = report.get("crypto", {})
        top_coins = crypto_data.get("top_coins", [])
        for coin in top_coins[:5]:
            symbol = coin.get("symbol", "unknown").upper()
            score = 0.0
            # Price momentum (24h)
            change_24h = coin.get("price_change_percentage_24h", 0) or 0
            if change_24h > 5:
                score += 1.5
            elif change_24h > 0:
                score += 0.5
            elif change_24h < -5:
                score -= 1.0
            scores.append({"ticker": symbol, "score": round(score, 2), "type": "crypto"})

        # Macro signals from bonds/forex/commodities
        bonds = report.get("bonds", {})
        if bonds.get("curve_inverted"):
            # Yield curve inversion is bearish — reflect in all scores
            for s in scores:
                if s["type"] == "stock":
                    s["score"] -= 0.5

        scores.sort(key=lambda x: x["score"], reverse=True)
        return scores[:15]
