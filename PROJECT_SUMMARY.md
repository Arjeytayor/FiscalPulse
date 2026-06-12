# FiscalPulse — Project Summary

> **Multi-Asset Financial Intelligence Engine** powered by NVIDIA NIM AI.
> Date: 2026-06-12 | Session: Multi-Asset Integration Complete

---

## 1. What Is FiscalPulse?

FiscalPulse is a Python-based financial intelligence platform that fetches, analyzes, and visualizes data across multiple asset classes using both free public APIs and NVIDIA NIM AI models. It provides a unified dashboard and CLI for tracking stocks, crypto, bonds, forex, and commodities with AI-powered risk analysis.

---

## 2. Supported Asset Classes

| Asset | Data Source | Dashboard Tab | CLI | Pipeline |
|:---|:---|:---:|:---:|:---:|
| **Stocks** | Yahoo Finance | ✅ Tab 1 | `screen` | ✅ |
| **Crypto** | CoinGecko | ✅ Tab 2 | `crypto` | ✅ |
| **Bonds** | FRED (St. Louis Fed) | ✅ Tab 3 | `bonds` | ✅ |
| **Forex** | Alpha Vantage | ✅ Tab 4 | `forex` | ✅ |
| **Commodities** | Yahoo Finance | ✅ Tab 5 | `commodities` | ✅ |
| **News Sentiment** | NewsAPI + NVIDIA NIM | ✅ Tab 6 | — | ✅ |
| **Technical Analysis** | Yahoo Finance | ✅ Tab 7 | — | ✅ |
| **10-K Risk Analysis** | SEC EDGAR + NVIDIA NIM | ✅ Tab 8 | `filing` | ✅ |

---

## 3. CLI Commands

```bash
# Individual asset classes
python run.py screen         # Fundamental screener (stocks)
python run.py crypto          # Top 20 coins + global metrics
python run.py bonds           # Treasury yield curve + credit spreads
python run.py forex           # Major FX rates
python run.py commodities     # Gold, Oil, Silver, etc.
python run.py filing AAPL     # 10-K risk analysis for a single ticker

# Unified operations
python run.py report          # Full daily report (all asset classes)
python run.py dashboard       # Launch Streamlit (localhost:8501)
python run.py test            # Health check (imports + file checks)
```

---

## 4. AI Model Routing (NVIDIA NIM)

| Task | Model | Purpose |
|:---|:---|:---|
| Bulk news sentiment | `meta/llama-3.1-8b-instruct` | Fast, cheap label classification |
| 10-K risk extraction | `stockmark/stockmark-2-100b-instruct` | Finance-native SEC jargon understanding |
| Structured JSON output | `deepseek-ai/deepseek-v4-flash` | Excellent instruction-following |
| Report synthesis | `meta/llama-4-maverick-17b-128e-instruct` | Deep reasoning for summaries |
| Fallback / light tasks | `meta/llama-3.3-70b-instruct` | Reliable mid-weight backup |

---

## 5. Data Sources & API Keys Required

| Source | Type | API Key | Free Tier |
|:---|:---|:---:|:---:|
| Yahoo Finance | Stocks, Commodities, Technicals | None | ✅ Unlimited |
| SEC EDGAR | 10-K Filings | None | ✅ Rate limited |
| CoinGecko | Crypto prices & market data | Optional (better limits) | ✅ Basic calls free |
| FRED (St. Louis Fed) | Treasury yields, macro data | Optional (better limits) | ✅ Unlimited |
| Alpha Vantage | Forex rates | Required | ✅ 5 req/min |
| NewsAPI | Financial headlines | Required | ✅ 100 req/day |
| NVIDIA NIM | AI analysis (sentiment, risk) | Required | Check your plan |

---

## 6. File Structure

```
FiscalPulse/
├── run.py                          # CLI entry point (9 commands)
├── config/
│   └── settings.py                 # API keys, tickers, model routing
├── src/
│   ├── data_fetchers/              # 8 data fetchers
│   │   ├── yahoo_finance.py        # Stocks, commodities, technical history
│   │   ├── crypto_client.py        # CoinGecko BTC, ETH, etc.
│   │   ├── bonds_client.py         # FRED Treasury yields & spreads
│   │   ├── forex_client.py         # Alpha Vantage FX rates
│   │   ├── commodities_client.py   # Yahoo Finance commodities
│   │   ├── newsapi_client.py       # Financial headlines
│   │   └── sec_edgar.py            # SEC 10-K filing fetch
│   ├── nim/                        # NVIDIA NIM AI integration
│   │   ├── client.py               # Base NIM API wrapper (retries, JSON)
│   │   ├── sentiment.py            # News sentiment analysis
│   │   ├── report_qa.py            # Report Q&A
│   │   └── sec_analysis.py         # 10-K risk factor extraction
│   ├── analysis/
│   │   ├── technical.py            # RSI, MACD, SMA, Bollinger Bands
│   │   └── sec_parser.py           # Item 1A extraction, HTML stripping
│   ├── pipeline/
│   │   └── daily_report.py         # Multi-asset pipeline (JSON output)
│   └── dashboard/
│       ├── app.py                  # Streamlit (8 tabs)
│       └── components.py           # Plotly chart helpers
├── tests/                          # Test files
│   └── archive/                    # Legacy test scripts
├── data/                           # Auto-created cache
├── outputs/                        # Auto-created reports
├── notebooks/                      # Jupyter notebooks (optional)
├── README.md                       # Full usage guide
├── .gitignore                      # Proper exclusions
└── requirements.txt                # Python dependencies
```

---

## 7. Daily Report JSON Structure

Running `python run.py report` produces a JSON with:

```jsonn {
  "date": "2026-06-12T12:32:00",
  "stocks": {
    "AAPL": {
      "fundamentals": { "pe_trailing": 28.5, ... },
      "technical": { "rsi": 62.3, "macd": 1.45, ... },
      "sentiment": { "average_sentiment": 0.35, ... },
      "risk_analysis": { "health_score": 7, "top_risks": [...] }
    },
    ... (18 tickers)
  },
  "crypto": {
    "top_coins": [...20 coins...],
    "global_market_cap": 2265746445000.0,
    "fear_greed": { "value": 65, "classification": "Greed" }
  },
  "bonds": {
    "yield_curve": { "1M": 3.69, "3M": 3.79, ..., "30Y": 5.03 },
    "curve_spread_10y2y": 0.42,
    "curve_inverted": false,
    "credit_spread": { "baa_yield": 5.23, ... }
  },
  "forex": {
    "EUR/USD": { "rate": 1.158, "bid": 1.1578, "ask": 1.1579 },
    ...
  },
  "commodities": {
    "gold": { "last_price": 4227.55, "day_change_percent": 3.35, ... },
    ...
  },
  "top_opportunities": [ ...ranked cross-asset opportunities... ]
}
```

---

## 8. Key Features

### Multi-Asset Pipeline
- Fetches data for 5 asset classes in a single run
- Cross-asset opportunity scoring (stocks + crypto + macro signals)
- Yield curve inversion signal feeds into stock scores (bearish adjustment)

### AI-Powered Analysis
- **News Sentiment**: Classifies headlines as bullish/bearish per ticker
- **10-K Risk Extraction**: Reads SEC filings, extracts top risk factors
- **Health Scoring**: 0–10 score based on risk factors, revenue trends, legal issues

### Technical Analysis
- RSI, MACD, SMA 20/50, Bollinger Bands
- Candlestick charts with volume overlay
- BB position indicator (Upper/Middle/Lower)

### Dashboard (8 Tabs)
- Fully interactive Plotly charts
- Real-time data fetching (not cached for dashboard)
- Color-coded tables with heatmaps

---

## 9. Performance

| Task | Typical Time | Notes |
|:---|:---:|:---|
| Health check | 2 seconds | Import verification |
| `python run.py crypto` | 5 seconds | 20 coins + global metrics |
| `python run.py bonds` | 10 seconds | 8 yield curve series + credit spread |
| `python run.py forex` | 30 seconds | 5–6 pairs (rate-limited by Alpha Vantage) |
| `python run.py report` | 5–10 minutes | Full pipeline (18 stocks + crypto/bonds/forex/commodities) |
| Dashboard load | 5–10 seconds | Per tab (independent data fetching) |

---

## 10. Known Notes

| Issue | Notes |
|:---|:---|
| **SEC EDGAR rate limits** | ~10 req/sec. Built-in delays in `sec_edgar.py` |
| **NIM 429 errors** | Exponential backoff with 3 retries in `NIMClient` |
| **NewsAPI free tier** | 100 requests/day. If exceeded, sentiment returns empty silently |
| **Alpha Vantage forex** | 5 requests/min. Pairs are fetched sequentially with natural delays |
| **HTML stripping** | `_strip_html()` handles modern XBRL. Legacy filings may need manual review |

---

## 11. Next Ideas (Future Sessions)

| Idea | Effort | Impact |
|:---|:---:|:---|
| **Telegram Bot** | 3–4 hrs | Daily push notifications |
| **Backtesting Engine** | 1–2 days | Test MA/RSI strategies historically |
| **Paper Trading** | 1 day | Connect Alpaca API |
| **ESG Scoring** | 2–3 days | Extract sustainability from 10-Ks |
| **PDF Report Export** | 1 day | Auto-generate PDF from daily JSON |

---

*Generated: 2026-06-12 | FiscalPulse Multi-Asset Integration Complete*
