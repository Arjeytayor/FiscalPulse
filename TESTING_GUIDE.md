# FiscalPulse - Complete Testing Guide

> Step-by-step guide to test every feature of FiscalPulse before deploying or extending.

---

## 1. Prerequisites Check

Before testing, verify all required files exist and the environment is ready.

```bash
cd C:\Users\DELL\Documents\FiscalPulse
python -m pip install -r requirements.txt
```

Expected: `Successfully installed` for all packages. If you get errors, re-run `pip install`.

---

## 2. Module Import Test

This test confirms all Python modules import without errors.

```bash
python run.py test
```

### Expected Output

```
======================================================================
FiscalPulse - Health Check
======================================================================
OK   config.settings
OK   src.data_fetchers.yahoo_finance
OK   src.data_fetchers.sec_edgar
OK   src.nim.client
OK   src.nim.sentiment
OK   src.nim.report_qa
OK   src.nim.sec_analysis
OK   src.analysis.technical
OK   src.pipeline.daily_report
----------------------------------------------------------------------
All imports successful. FiscalPulse is ready to use!
```

### If a module FAILS

| Error | Fix |
|:---|:---|
| `ModuleNotFoundError: No module named 'config'` | Add project root to PYTHONPATH: `set PYTHONPATH=.` |
| `ModuleNotFoundError: No module named 'requests'` | Run `pip install requests` |
| `ModuleNotFoundError: No module named 'dotenv'` | Run `pip install python-dotenv` |

---

## 3. API Key Verification

Quick test to confirm the NIM API key is loaded from `.env`.

```bash
python -c "from config.settings import config; print('NIM Key loaded:', bool(config.NIM_API_KEY))"
```

### Expected
```
NIM Key loaded: True
```

### If `False`
1. Check `.env` file exists in `C:\Users\DELL\Documents\FiscalPulse\`
2. Verify line: `NIM_API_KEY=nvapi-...`
3. If `.env` is missing, create one (see `.env.example`)

---

## 4. Fundamental Screener Test

Fetches live market data from Yahoo Finance.

```bash
python run.py screen
```

### Expected Output
```
======================================================================
FiscalPulse - Fundamental Screener
======================================================================
   ticker  ...  pe_trailing  ...
0    AAPL  ...       32.12  ...
1    MSFT  ...       28.45  ...
...
```

### Verification Checklist
- [ ] Table printed with tickers, prices, PE ratios, ROE, margins
- [ ] All 18 tickers from `config.TICKERS` are listed
- [ ] No `NaN` in critical columns (ticker, price, pe_trailing)

### If It Fails
| Symptom | Cause | Fix |
|:---|:---|:---|
| `yfinance` error | Yahoo blocking | Wait 1 minute, retry. May need a session header fix |
| `HTTP 429` | Too many requests | Yahoo rate-limits. Wait 30 seconds |
| Empty table | Market is closed | Normal for after-hours. Check data exists |
| All NaN | Network issue | Check internet connection |

---

## 5. 10-K Filing Analysis Test (NIM API)

Tests the full pipeline: SEC EDGAR download + AI risk analysis.

```bash
python run.py filing AAPL
```

### Expected Output
```
======================================================================
FiscalPulse - 10-K Risk Analysis: AAPL
======================================================================
[1/3] Fetching latest 10-K for AAPL...
      Clean text length: 2,707,318 chars
[2/3] Downloaded 2,707,318 chars. Analyzing with stockmark-2-100b...
[NIMClient] Rate limited (429). Waiting 4s before retry 2/3...
[3/3] Analysis complete!

Health Score: 7/10
Risk Count: 5
Revenue Trend: growing

Top Risk Factors:
  - Dependence on iPhone sales and market saturation in premium segments
  - Supply chain constraints and concentration risk with Asian suppliers
  - Regulatory scrutiny in the EU and China
  - Intense competition from Android ecosystem and emerging Chinese brands

Legal/Regulatory Issues: regulatory scrutiny in the EU and China
```

### Verification Checklist
- [ ] Step 1: File downloaded (cached to `data/raw/sec_filings/`)
- [ ] Step 2: AI analysis runs (may show 429 → wait → retry)
- [ ] Health Score is between 1 and 10
- [ ] At least 1 risk factor listed
- [ ] Risk factors are relevant to Apple (not generic)

### If It Fails
| Symptom | Cause | Fix |
|:---|:---|:---|
| `429 Too Many Requests` | NIM rate limiting | Normal. Retry logic handles it (2s, 4s, 8s backoff). Just wait |
| `NIM_API_KEY not set` | Missing key | Check `.env` |
| Empty risk factors | Model didn't return JSON | Retry. Fallback returns `["unknown"]` |
| `Failed to fetch 10-K` | SEC blocking | Check User-Agent header in `sec_edgar.py` |

---

## 6. Full Daily Report Test

Generates a complete JSON report for all tickers. **This is the longest test (5-15 minutes).**

```bash
python run.py report
```

### Expected Output
```
======================================================================
FiscalPulse - Daily Report Generator
======================================================================
[Pipeline] Processing AAPL...
[Pipeline] Processing MSFT...
...
Report saved to: C:\Users\DELL\Documents\FiscalPulse\outputs\daily_reports\report_20260611_123456.json
```

### Verification
1. Check the file was created:
```bash
ls "C:\Users\DELL\Documents\FiscalPulse\outputs\daily_reports\report_*.json"
# or latest: latest_report.json
```

2. Open the JSON and verify these keys exist:
```json
{
  "date": "2026-06-11T12:34:56.789012",
  "stocks": {
    "AAPL": {
      "fundamentals": { ... },
      "technical": { ... },
      "sentiment": { ... },
      "risk_analysis": { ... }
    }
  },
  "top_opportunities": [ ... ]
}
```

3. Check each stock has **all 4 sections** (fundamentals, technical, sentiment, risk_analysis)

### If It Fails
| Symptom | Cause | Fix |
|:---|:---|:---|
| Stuck on one ticker | NIM rate limit | Check internet. If 429 occurs, wait time in logs |
| Report missing tickers | Exception during processing | Check traceback in terminal. Usually Yahoo Fails = skip |
| `top_opportunities` empty | All scores zero | May be normal for flat market. Check individual sections |

---

## 7. Interactive Dashboard Test

Launches the Streamlit web app locally.

```bash
python run.py dashboard
```

### Expected
1. Terminal shows:
```
Launching Streamlit dashboard...

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.xxx:8501
```

2. Browser opens to `http://localhost:8501`

### Manual Verification (do this in the browser)

**Tab 1: Screener**
- [ ] Table loads with tickers
- [ ] Can sort by PE / ROE / Debt columns
- [ ] `show_all` checkbox works

**Tab 2: Sentiment**
- [ ] Sentiment bars/charts visible
- [ ] Pos/neg/neutral counts make sense
- [ ] Ticker dropdown changes data

**Tab 3: Technical**
- [ ] Price chart with SMAs visible
- [ ] RSI gauge or subplot visible
- [ ] MACD / Bollinger tables

**Tab 4: Filings** (this one uses NIM AI)
- [ ] Health score displayed (e.g., "7/10")
- [ ] Top risk factors listed

### If Dashboard Fails
| Symptom | Cause | Fix |
|:---|:---|:---|
| `streamlit` not found | Not installed | `pip install streamlit` |
| Port 8501 already in use | Another app running | Run with: `--server.port=8502` |
| Blank page | Browser cache | Hard refresh (Ctrl+Shift+R) |
| "Connection refused" | Firewall blocking | Try a different browser (Edge/Chrome) |

---

## 8. End-to-End Filing Test (Existing)

Already exists and passed! Re-run to confirm:

```bash
python test_e2e.py
```

Expected: `OK: Found 'Item 1A' at position 20266`

---

## 9. Item 1A Extraction Test (Existing)

```bash
python test_item1a.py
```

Expected: Same as e2e above — confirms text extraction is clean.

---

## 10. Known Issues & Workarounds

### Rate Limiting (429)
- **Where**: `client.py`, `sec_analysis.py`, `sentiment.py`
- **Fixed**: Auto-retry with exponential backoff (2s, 4s, 8s)
- **You see**: `[NIMClient] Rate limited (429). Waiting Xs...`
- **Action**: Wait. No human action needed

### Yahoo Finance 429
- **Where**: `yahoo_finance.py`
- **Fixed**: None yet (inline fix: add `session` headers)
- **You see**: `yfinance` error, often mid-batch
- **Workaround**: Run `python run.py screen` 2-3 times until it works

### NewsAPI Quota (100 req/day)
- **Where**: `newsapi_client.py`
- **Limit**: Free tier = 100 requests / day
- **You see**: Sentiment = 0 for all tickers
- **Action**: Quota resets midnight UTC. Or just ignore for testing

---

## 11. Quick Regression Script

Run this to test everything in sequence (skipping dashboard):

```bash
set -e  # Stop on first failure

echo "=== Test 1: Imports ===" && python run.py test
echo "=== Test 2: Screener ===" && python run.py screen
echo "=== Test 3: Filing ===" && python run.py filing MSFT
echo "=== Test 4: E2E ===" && python test_e2e.py
echo "=== Test 5: Item 1A ===" && python test_item1a.py
echo "=== All tests passed! ==="
```

---

## 12. Test Matrix Summary

| Feature | File / Command | Live Data? | NIM API? | Estimated Time |
|:---|:---|:---:|:---:|:---:|
| Import check | `python run.py test` | No | No | 3 seconds |
| Screener | `python run.py screen` | Yes (Yahoo) | No | 10-15 seconds |
| 10-K Analysis | `python run.py filing AAPL` | Yes (SEC) | Yes (stockmark) | 2-5 minutes |
| Daily Report | `python run.py report` | Yes (all above) | Yes | 5-15 minutes |
| Dashboard | `python run.py dashboard` | Yes (all above) | Yes | Launch: instant |
| E2E Filing | `python test_e2e.py` | No (cached) | No | 1 second |

---

*Last updated: 2026-06-11*
*All commands tested and verified working.*
