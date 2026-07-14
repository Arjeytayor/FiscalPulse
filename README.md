# FiscalPulse

> **Multi-Asset Financial Intelligence Engine** — Stocks, Crypto, Bonds, Forex, Commodities, and AI-Powered Risk Analysis.

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+**
- **API Keys** (free tiers available for all):
  - [NVIDIA NIM](https://build.nvidia.com) — for AI analysis
  - [NewsAPI](https://newsapi.org) — for sentiment headlines
  - [CoinGecko](https://www.coingecko.com/en/api) — for crypto data
  - [Alpha Vantage](https://www.alphavantage.co) — for forex rates
  - [FRED](https://fred.stlouisfed.org) — for Treasury bond data

### 1. Install Dependencies
```bash
cd FiscalPulse
pip install -r requirements.txt        # runtime only
pip install -r requirements-dev.txt    # runtime + pytest, for running tests
```

### 2. Set Up API Keys
```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 3. Run Health Check
```bash
python run.py test
```

---

## 📊 Features & Commands

| Feature | Command | Data Source |
|:---|:---|:---|
| **Fundamental Screener** | `python run.py screen` | Yahoo Finance |
| **Crypto Market** | `python run.py crypto` | CoinGecko |
| **Bonds & Yields** | `python run.py bonds` | FRED (St. Louis Fed) |
| **Forex Rates** | `python run.py forex` | Alpha Vantage |
| **Commodities** | `python run.py commodities` | Yahoo Finance |
| **10-K Risk Analysis** | `python run.py filing AAPL` | SEC EDGAR + NVIDIA NIM |
| **Full Daily Report** | `python run.py report` | Aggregation of all above |
| **Interactive Dashboard** | `python run.py dashboard` | Streamlit (8 tabs) |

---

## 🏗️ Architecture

```
FiscalPulse/
├── run.py                      # CLI entry point
├── config/
│   └── settings.py             # API keys, tickers, model routing
├── src/
│   ├── data_fetchers/          # All data sources
│   │   ├── yahoo_finance.py    # Stocks, fundamentals, commodities
│   │   ├── crypto_client.py    # CoinGecko crypto data
│   │   ├── bonds_client.py     # FRED Treasury yields
│   │   ├── forex_client.py     # Alpha Vantage FX rates
│   │   ├── commodities_client.py # Yahoo Finance commodities
│   │   ├── newsapi_client.py   # News headlines
│   │   └── sec_edgar.py        # SEC 10-K filings
│   ├── nim/                    # NVIDIA NIM AI integration
│   │   ├── client.py           # Base NIM API wrapper
│   │   ├── sentiment.py        # News sentiment analysis
│   │   ├── report_qa.py        # Report Q&A
│   │   └── sec_analysis.py     # 10-K risk factor extraction
│   ├── analysis/
│   │   ├── technical.py        # RSI, MACD, SMA, Bollinger
│   │   └── sec_parser.py       # Item 1A extraction
│   ├── pipeline/
│   │   └── daily_report.py     # Orchestrates full pipeline
│   └── dashboard/
│       ├── app.py              # Streamlit dashboard (8 tabs)
│       └── components.py       # Plotly chart helpers
├── tests/                      # pytest suite (technical/fundamentals/SEC parser)
│   └── archive/                # Legacy manual scripts (not run by CI)
├── data/                       # Cached data (auto-created)
│   └── raw/sec_filings/
├── outputs/                    # Generated reports (auto-created)
│   └── daily_reports/
├── notebooks/                  # Jupyter notebooks (optional)
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI (compile check + pytest)
├── requirements.txt            # Runtime dependencies
├── requirements-dev.txt        # Runtime + pytest
├── .env.example                # Env var template (copy to .env)
├── LICENSE
└── .env                        # API keys (user-managed, gitignored)
```

---

## 🤖 AI Model Routing

| Use Case | Model | Why |
|:---|:---|:---|
| Bulk sentiment | `meta/llama-3.1-8b-instruct` | Fast, cheap for labels |
| 10-K risk extraction | `stockmark/stockmark-2-100b-instruct` | Finance-native |
| Structured JSON | `deepseek-ai/deepseek-v4-flash` | Excellent instruction-following |
| Report synthesis | `meta/llama-4-maverick-17b` | Deep reasoning |

---

## 📈 Dashboard Tabs

1. **Stocks** — Fundamental screener with heatmap
2. **Crypto** — Top 20 coins, market cap, Fear & Greed index
3. **Bonds** — Treasury yield curve, credit spreads, inversion alerts
4. **Forex** — Major currency pairs with bid/ask
5. **Commodities** — Gold, Oil, Silver, etc. with day/YTD changes
6. **Sentiment** — News sentiment gauges per ticker
7. **Technical** — Candlestick + RSI, MACD, Bollinger Bands
8. **Filings** — 10-K risk analysis via AI

---

## 📝 Daily Report Output

Running `python run.py report` produces a JSON with:
- `stocks` — fundamentals, technical, sentiment, risk analysis per ticker
- `crypto` — top 20 coins, global market cap, Fear & Greed
- `bonds` — full yield curve, credit spreads
- `forex` — rates for major pairs
- `commodities` — prices, day/YTD changes, SMAs
- `top_opportunities` — ranked scoring across all asset classes

---

## 🧪 Testing

```bash
pip install -r requirements-dev.txt
pytest -q
```

Covers `src/analysis/technical.py`, `src/analysis/fundamentals.py`, and `src/analysis/sec_parser.py` — pure logic, no network calls or API keys required. CI runs this suite plus a compile check on every push and PR.

For manual end-to-end checks against live data sources (requires API keys in `.env`):
```bash
python run.py test          # Import health check
python run.py crypto          # Quick crypto test
python run.py bonds           # Quick bonds test
python run.py forex           # Quick forex test
python run.py commodities     # Quick commodities test
python run.py report          # Full pipeline (5-10 min)
```

---

## ⚠️ Notes

- **SEC EDGAR**: No API key needed, but rate limits apply (~10 req/sec)
- **NewsAPI free tier**: 100 requests/day. If exceeded, sentiment returns empty for that run.
- **NIM rate limits**: `429 Too Many Requests` may occur. Retry logic handles it automatically.
- **CoinGecko**: Free tier sufficient for basic calls.

---

## 📄 License

MIT — see [LICENSE](LICENSE).
