#!/usr/bin/env python3
"""
FiscalPulse - Entry Point
=========================
Usage:
    python run.py screen        # Fundamental screener
    python run.py report        # Generate daily report
    python run.py dashboard     # Launch Streamlit
    python run.py filing AAPL   # Analyze 10-K risk factors
    python run.py crypto        # Crypto market data
    python run.py bonds         # US Treasury yields
    python run.py forex         # FX rates
    python run.py commodities   # Commodity prices
    python run.py test          # Quick health check
"""

import argparse
import json
import sys
from pathlib import Path

# Ensure project root on PYTHONPATH
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import config  # noqa: E402


def cmd_screen() -> None:
    """Run fundamental screener."""
    from src.data_fetchers.yahoo_finance import YahooFinanceClient

    print("=" * 70)
    print("FiscalPulse - Fundamental Screener")
    print("=" * 70)
    client = YahooFinanceClient()
    results = client.screen_stocks(config.TICKERS)
    if not results.empty:
        print(results.to_string(index=False))
    else:
        print("No stocks passed the screening criteria.")


def cmd_report() -> None:
    """Generate and persist a daily report."""
    from src.pipeline.daily_report import DailyReportPipeline
    from datetime import datetime

    print("=" * 70)
    print("FiscalPulse - Daily Report Generator")
    print("=" * 70)
    pipeline = DailyReportPipeline()
    report = pipeline.run(config.TICKERS)

    out_dir = PROJECT_ROOT / "outputs" / "daily_reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"report_{timestamp}.json"

    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, default=str)

    print(f"\nReport saved to: {out_path}")


def cmd_dashboard() -> None:
    """Launch Streamlit dashboard."""
    import subprocess

    app_path = PROJECT_ROOT / "src" / "dashboard" / "app.py"
    print("Launching Streamlit dashboard...")
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app_path)])


def cmd_filing(args) -> None:
    """Analyze latest 10-K risk factors for a single ticker."""
    from src.data_fetchers.sec_edgar import EDGARFetcher
    from src.nim.sec_analysis import TenKRiskAnalyzer
    import json

    ticker = args.ticker.upper()
    print("=" * 70)
    print(f"FiscalPulse - 10-K Risk Analysis: {ticker}")
    print("=" * 70)

    # Fetch
    print(f"[1/3] Fetching latest 10-K for {ticker}...")
    fetcher = EDGARFetcher()
    filing_text = fetcher.get_latest_10k_text(ticker)

    if not filing_text:
        print(f"Failed to fetch 10-K for {ticker}.")
        return

    print(f"[2/3] Downloaded {len(filing_text):,} chars. Analyzing with {config.MODEL_COMPLEX}...")

    # Analyze
    analyzer = TenKRiskAnalyzer()
    result = analyzer.analyze_risk_factors(filing_text)

    print(f"[3/3] Analysis complete!")
    print(f"\nHealth Score: {result.get('health_score', 'N/A')}/10")
    print(f"Risk Count: {result.get('risk_count', 0)}")
    print(f"Revenue Trend: {result.get('revenue_trend', 'N/A')}")
    print(f"\nTop Risk Factors:")
    for risk in result.get("top_risks", []):
        print(f"  - {risk}")
    if result.get("legal_issues") and result["legal_issues"] != "None detected":
        print(f"\nLegal/Regulatory Issues: {result['legal_issues']}")


def cmd_crypto() -> None:
    """Fetch and display crypto market data."""
    from src.data_fetchers.crypto_client import CryptoClient

    print("=" * 70)
    print("FiscalPulse - Crypto Market Data")
    print("=" * 70)

    client = CryptoClient(api_key=config.COINGECKO_API_KEY)
    coins = client.get_top_coins(limit=20)
    metrics = client.get_global_metrics()
    fear_greed = client.get_fear_and_greed_index()

    if not coins:
        print("Could not fetch crypto data. Check your CoinGecko API key.")
        return

    print(f"\nGlobal Market Cap: ${metrics.get('total_market_cap_usd', 0):,.0f}")
    print(f"24h Volume: ${metrics.get('total_volume_usd', 0):,.0f}")
    print(f"Bitcoin Dominance: {metrics.get('bitcoin_dominance', 0):.1f}%")
    print(f"Fear & Greed Index: {fear_greed.get('value', 50)} ({fear_greed.get('classification', 'Neutral')})\n")

    print(f"{'Symbol':<10} {'Name':<20} {'Price':>14} {'24h%':>10} {'Market Cap':>18} {'Volume':>18}")
    print("-" * 100)
    for c in coins:
        print(
            f"{c.get('symbol', '').upper():<10} "
            f"{c.get('name', '')[:19]:<20} "
            f"${c.get('current_price', 0):>12,.2f} "
            f"{c.get('price_change_percentage_24h', 0):>+9.2f}% "
            f"${c.get('market_cap', 0):>16,.0f} "
            f"${c.get('total_volume', 0):>16,.0f}"
        )


def cmd_bonds() -> None:
    """Fetch and display US Treasury and fixed income data."""
    from src.data_fetchers.bonds_client import BondsClient

    print("=" * 70)
    print("FiscalPulse - Bonds & Fixed Income")
    print("=" * 70)

    client = BondsClient(api_key=config.FRED_API_KEY)
    yield_curve = client.get_yield_curve_snapshot()
    spreads = client.get_credit_spread()

    if not yield_curve:
        print("Could not fetch bond data. Check your FRED API key.")
        return

    print("\n--- Treasury Yield Curve ---")
    for label, _ in config.BOND_SERIES:
        value = yield_curve.get(label)
        if value is not None:
            print(f"  {label:<4} {value:.2f}%")
        else:
            print(f"  {label:<4} N/A")

    spread = yield_curve.get("curve_spread_10y2y")
    if spread is not None:
        print(f"\n10Y - 2Y Spread: {spread:.2f}%")
        if yield_curve.get("curve_inverted"):
            print("** YIELD CURVE IS INVERTED — historically associated with recessions **")

    if spreads:
        print("\n--- Credit Spreads ---")
        print(f"  BAA Yield:    {spreads.get('baa_yeild', 0):.2f}%")
        print(f"  10Y Treasury: {spreads.get('treasury_10y', 0):.2f}%")
        print(f"  Credit Spread:{spreads.get('credit_spread', 0):.2f}%")


def cmd_forex() -> None:
    """Fetch and display foreign exchange rates."""
    from src.data_fetchers.forex_client import ForexClient

    print("=" * 70)
    print("FiscalPulse - Foreign Exchange Rates")
    print("=" * 70)

    client = ForexClient(api_key=config.ALPHA_VANTAGE_API_KEY)
    pairs = config.FOREX_PAIRS

    data = []
    for base, quote in pairs:
        fx = client.get_exchange_rate(base, quote)
        if fx and fx.get("rate"):
            data.append(fx)

    if not data:
        print("Could not fetch forex data. Check your Alpha Vantage API key.")
        return

    print(f"\n{'Pair':<12} {'Rate':>12} {'Bid':>12} {'Ask':>12} {'Last Refreshed'}")
    print("-" * 65)
    for d in data:
        print(
            f"{d['pair']:<12} "
            f"{d['rate']:>12.5f} "
            f"{d['bid']:>12.5f} "
            f"{d['ask']:>12.5f} "
            f"{d['last_refreshed']}"
        )


def cmd_commodities() -> None:
    """Fetch and display commodity prices."""
    from src.data_fetchers.commodities_client import CommoditiesClient

    print("=" * 70)
    print("FiscalPulse - Commodity Prices")
    print("=" * 70)

    client = CommoditiesClient()
    all_data = client.get_all_commodities()

    if not all_data:
        print("Could not fetch commodity data.")
        return

    print(f"\n{'Commodity':<20} {'Ticker':<10} {'Price':>12} {'Day%':>8} {'YTD%':>8} {'SMA20':>10} {'52W High':>10} {'52W Low':>10}")
    print("-" * 115)
    for name, data in all_data.items():
        if not data:
            continue
        print(
            f"{data['name']:<20} "
            f"{data['ticker']:<10} "
            f"${data['last_price']:>10,.2f} "
            f"{data['day_change_percent']:>+7.2f}% "
            f"{data['ytd_change_percent']:>+7.2f}% "
            f"${data['sma_20']:>8,.2f} "
            f"${data['high_52w']:>8,.2f} "
            f"${data['low_52w']:>8,.2f}"
        )


def cmd_test() -> None:
    """Run a quick health check."""
    import importlib

    print("=" * 70)
    print("FiscalPulse - Health Check")
    print("=" * 70)

    modules = [
        "config.settings",
        "src.data_fetchers.yahoo_finance",
        "src.data_fetchers.crypto_client",
        "src.data_fetchers.bonds_client",
        "src.data_fetchers.forex_client",
        "src.data_fetchers.commodities_client",
        "src.data_fetchers.sec_edgar",
        "src.nim.client",
        "src.nim.sentiment",
        "src.nim.report_qa",
        "src.nim.sec_analysis",
        "src.analysis.technical",
        "src.pipeline.daily_report",
    ]
    ok = True
    for mod in modules:
        try:
            importlib.import_module(mod)
            print(f"OK   {mod}")
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {mod}: {exc}")
            ok = False

    print("-" * 70)
    if ok:
        print("All imports successful. FiscalPulse is ready to use!")
    else:
        print("Some modules failed to import. Check dependencies.")


def main() -> None:
    parser = argparse.ArgumentParser(description="FiscalPulse CLI")
    sub = parser.add_subparsers(dest="command", help="Available commands")

    sub.add_parser("screen", help="Run fundamental screener")
    sub.add_parser("report", help="Generate daily report")
    sub.add_parser("dashboard", help="Launch Streamlit dashboard")
    filing_parser = sub.add_parser("filing", help="Analyze latest 10-K risk factors")
    filing_parser.add_argument("ticker", help="Stock ticker (e.g. AAPL)")
    sub.add_parser("crypto", help="Crypto market data")
    sub.add_parser("bonds", help="US Treasury yields")
    sub.add_parser("forex", help="FX rates")
    sub.add_parser("commodities", help="Commodity prices")
    sub.add_parser("test", help="Run health check")

    args = parser.parse_args()
    commands = {
        "screen": cmd_screen,
        "report": cmd_report,
        "dashboard": cmd_dashboard,
        "filing": cmd_filing,
        "crypto": cmd_crypto,
        "bonds": cmd_bonds,
        "forex": cmd_forex,
        "commodities": cmd_commodities,
        "test": cmd_test,
    }
    if args.command is None or args.command not in commands:
        parser.print_help()
        sys.exit(1)

    # filing command needs args
    if args.command == "filing":
        commands[args.command](args)
    else:
        commands[args.command]()


if __name__ == "__main__":
    main()
