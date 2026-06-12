"""
FiscalPulse - Multi-Asset Streamlit Dashboard
=============================================
Stocks | Crypto | Bonds | Forex | Commodities | Sentiment | Technical | Filings
"""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import config  # noqa: E402
from src.data_fetchers.yahoo_finance import YahooFinanceClient  # noqa: E402
from src.data_fetchers.crypto_client import CryptoClient  # noqa: E402
from src.data_fetchers.bonds_client import BondsClient  # noqa: E402
from src.data_fetchers.forex_client import ForexClient  # noqa: E402
from src.data_fetchers.commodities_client import CommoditiesClient  # noqa: E402
from src.analysis.technical import TechnicalAnalyzer  # noqa: E402
from src.pipeline.daily_report import DailyReportPipeline  # noqa: E402
from src.dashboard.components import render_candlestick, render_sentiment_gauge  # noqa: E402

yf_client = YahooFinanceClient()
crypto_client = CryptoClient(api_key=config.COINGECKO_API_KEY)
bonds_client = BondsClient(api_key=config.FRED_API_KEY)
forex_client = ForexClient(api_key=config.ALPHA_VANTAGE_API_KEY)
comm_client = CommoditiesClient()

st.set_page_config(
    page_title="FiscalPulse | Financial Intelligence",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

@st.cache_data(ttl=3600)
def load_or_generate_report(force: bool = False) -> dict:
    cache_path = PROJECT_ROOT / "outputs" / "daily_reports" / "latest_report.json"
    if not force and cache_path.exists():
        with open(cache_path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    with st.spinner("Generating comprehensive report..."):
        pipeline = DailyReportPipeline()
        report = pipeline.run(config.TICKERS)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, default=str)
        return report


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
st.sidebar.title("FiscalPulse")
st.sidebar.markdown("_Financial intelligence powered by NVIDIA NIM._")
st.sidebar.header("Configuration")
tickers_input = st.sidebar.text_input("Tickers (comma-separated)", ", ".join(config.TICKERS[:8]))
tickers = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]
st.sidebar.markdown("---")
if st.sidebar.button("Re-run Full Pipeline"):
    report = load_or_generate_report(force=True)
else:
    report = load_or_generate_report()

# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
st.title("Financial Intelligence Dashboard")
st.caption(f"Watchlist: {', '.join(tickers)}")

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(
    ["Stocks", "Crypto", "Bonds", "Forex", "Commodities", "Sentiment", "Technical", "Filings"]
)

# ============================= TAB 1: Stocks =================================
with tab1:
    st.header("Fundamental Screener")
    screener_data = []
    for t in tickers:
        try:
            screener_data.append(yf_client.get_fundamentals(t))
        except Exception:
            st.warning(f"Could not fetch {t}")

    if screener_data:
        df_screen = pd.DataFrame(screener_data)
        if not df_screen.empty:
            df_screen = df_screen.set_index("ticker")
            st.dataframe(
                df_screen.style.background_gradient(
                    subset=["pe_trailing", "roe", "debt_to_equity", "profit_margin"],
                    cmap="RdYlGn",
                ),
                width="stretch",
            )
    else:
        st.info("No screener data available.")


# =========================== TAB 2: Crypto ===================================
with tab2:
    st.header("Crypto Market")

    with st.spinner("Fetching crypto data..."):
        coins = crypto_client.get_top_coins(limit=20)
        global_metrics = crypto_client.get_global_metrics()
        fear_greed = crypto_client.get_fear_and_greed_index()

    if coins:
        col1, col2, col3 = st.columns(3)
        col1.metric("Global Market Cap", f"${global_metrics.get('total_market_cap_usd', 0):,.0f}")
        col2.metric("24h Volume", f"${global_metrics.get('total_volume_usd', 0):,.0f}")
        col3.metric("Bitcoin Dominance", f"{global_metrics.get('bitcoin_dominance', 0):.1f}%")

        st.metric(
            "Fear & Greed Index",
            f"{fear_greed.get('value', 50)} ({fear_greed.get('classification', 'Neutral')})",
            help="0 = Extreme Fear, 100 = Extreme Greed"
        )

        st.subheader("Top Cryptocurrencies")
        crypto_df = pd.DataFrame([
            {
                "symbol": c.get("symbol", "").upper(),
                "name": c.get("name", ""),
                "price": f"${c.get('current_price', 0):,.2f}",
                "change_24h": f"{c.get('price_change_percentage_24h', 0):.2f}%",
                "market_cap": f"${c.get('market_cap', 0):,.0f}",
                "volume_24h": f"${c.get('total_volume', 0):,.0f}",
            }
            for c in coins
        ])
        st.dataframe(crypto_df, width="stretch", hide_index=True)
    else:
        st.info("Could not fetch crypto data. Check your CoinGecko API key.")


# ============================ TAB 3: Bonds ===================================
with tab3:
    st.header("Bonds & Fixed Income")

    with st.spinner("Fetching Treasury data..."):
        yield_curve = bonds_client.get_yield_curve_snapshot()

    if yield_curve:
        st.subheader("Treasury Yield Curve")
        yc_cols = st.columns(4)
        for idx, (label, series) in enumerate(config.BOND_SERIES):
            value = yield_curve.get(label)
            with yc_cols[idx % 4]:
                if value is not None:
                    st.metric(f"{label}", f"{value:.2f}%")
                else:
                    st.metric(f"{label}", "N/A")

        if yield_curve.get("curve_inverted"):
            st.error("**Yield Curve Inverted!** 10Y - 2Y spread is negative. Historically associated with recessions.")
        elif yield_curve.get("curve_spread_10y2y") is not None:
            spread = yield_curve["curve_spread_10y2y"]
            st.info(f"10Y-2Y Spread: {spread:.2f}% ({'Flat' if spread < 0.5 else 'Normal'})")

        st.subheader("Credit Spreads")
        spreads = bonds_client.get_credit_spread()
        if spreads:
            cols = st.columns(3)
            cols[0].metric("BAA Yield", f"{spreads.get('baa_yeild', 0):.2f}%")
            cols[1].metric("10Y Treasury", f"{spreads.get('treasury_10y', 0):.2f}%")
            cols[2].metric("Credit Spread", f"{spreads.get('credit_spread', 0):.2f}%")
    else:
        st.info("Could not fetch bond data. Check your FRED API key.")


# ============================ TAB 4: Forex ==================================
with tab4:
    st.header("Foreign Exchange")

    with st.spinner("Fetching forex rates..."):
        forex_data = []
        for base, quote in config.FOREX_PAIRS:
            data = forex_client.get_exchange_rate(base, quote)
            if data and data["rate"]:
                forex_data.append(data)

    if forex_data:
        st.subheader("Major Currency Pairs")
        fx_df = pd.DataFrame([
            {
                "pair": d["pair"],
                "rate": d["rate"],
                "bid": d["bid"],
                "ask": d["ask"],
                "last_refreshed": d["last_refreshed"],
            }
            for d in forex_data
        ])
        st.dataframe(fx_df, width="stretch", hide_index=True)
    else:
        st.info("Could not fetch forex data. Check your Alpha Vantage API key.")


# =========================== TAB 5: Commodities ==============================
with tab5:
    st.header("Commodity Prices")

    with st.spinner("Fetching commodity data..."):
        comm_data = comm_client.get_all_commodities()

    if comm_data:
        st.subheader("Latest Prices")
        comm_rows = []
        for name, data in comm_data.items():
            if data:
                comm_rows.append({
                    "commodity": data["name"],
                    "ticker": data["ticker"],
                    "last_price": data["last_price"],
                    "day_change": f"{data['day_change_percent']:.2f}%",
                    "ytd_change": f"{data['ytd_change_percent']:.2f}%",
                    "sma_20": data["sma_20"],
                    "52w_high": data["high_52w"],
                    "52w_low": data["low_52w"],
                })

        if comm_rows:
            comm_df = pd.DataFrame(comm_rows)
            st.dataframe(comm_df, width="stretch", hide_index=True)
        else:
            st.info("No commodity data available.")
    else:
        st.info("Could not fetch commodity data.")


# =========================== TAB 6: Sentiment ==============================
with tab6:
    st.header("News Sentiment Feed")

    if report and "stocks" in report:
        sentiment_rows = []
        for t in tickers:
            s = report["stocks"].get(t, {}).get("sentiment", {})
            if s:
                sentiment_rows.append(
                    {
                        "ticker": t,
                        "avg_sentiment": s.get("average_sentiment", 0),
                        "positive": s.get("positive_count", 0),
                        "negative": s.get("negative_count", 0),
                        "articles": s.get("article_count", 0),
                    }
                )
        if sentiment_rows:
            df_sent = pd.DataFrame(sentiment_rows).set_index("ticker")
            st.dataframe(df_sent, width="stretch")

            st.subheader("Sentiment Gauges")
            gauge_cols = st.columns(min(len(sentiment_rows), 4))
            for idx, row in enumerate(sentiment_rows):
                with gauge_cols[idx % 4]:
                    sentiment_val = row.get("avg_sentiment", 0)
                    fig = render_sentiment_gauge(sentiment_val)
                    st.plotly_chart(fig, width="stretch")
                    st.caption(f"{row['ticker']} ({sentiment_val:+.2f})")
        else:
            st.info("No sentiment data. Run the full pipeline to generate.")
    else:
        st.info("Run the full pipeline to see sentiment data.")


# =========================== TAB 7: Technical ================================
with tab7:
    st.header("Technical Analysis")

    if not tickers:
        st.warning("Please enter at least one ticker.")
    else:
        chosen = st.selectbox("Select ticker to analyse", tickers)
        try:
            price_df = yf_client.get_price_history(chosen)
            tech = TechnicalAnalyzer(price_df)
            tech.add_moving_averages([20, 50]).add_rsi().add_macd().add_bollinger()
            summary = tech.get_summary()

            col1, col2, col3, col4, col5 = st.columns(5)
            col1.metric("Price", summary["price"])
            col2.metric("SMA 20", summary["sma_20"])
            col3.metric("RSI", summary["rsi"])
            col4.metric("MACD", summary["macd"])
            col5.metric("BB Position", summary["bb_position"])

            st.plotly_chart(render_candlestick(price_df, chosen, show_volume=True), width="stretch")
        except Exception as exc:
            st.error(f"Error loading {chosen}: {exc}")


# ============================ TAB 8: Filings =================================
with tab8:
    st.header("10-K Risk Analysis (Item 1A)")

    if report and "stocks" in report:
        for t in tickers:
            risk = report["stocks"].get(t, {}).get("risk_analysis", {})
            if not risk or not risk.get("top_risks"):
                continue

            with st.expander(f"{t} — Risk Analysis"):
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("Health Score", f"{risk.get('health_score', 'N/A')}/10")
                col_b.metric("Risk Count", risk.get("risk_count", 0))
                col_c.metric("Revenue Trend", risk.get("revenue_trend", "N/A"))

                st.subheader("Top Risk Factors")
                for risk_item in risk.get("top_risks", [])[:5]:
                    st.markdown(f"- {risk_item}")

                if risk.get("legal_issues") and risk["legal_issues"] != "N/A":
                    st.subheader("Legal / Regulatory Issues")
                    st.write(risk["legal_issues"])
    else:
        st.info("Run the full pipeline to generate 10-K risk analysis.")


# --------------------------------------------------------------------------- #
# Footer
# --------------------------------------------------------------------------- #
st.markdown("---")
st.caption("Built with yfinance, NVIDIA NIM, Streamlit & Plotly")
