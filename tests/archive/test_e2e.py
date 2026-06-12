#!/usr/bin/env python3
"""End-to-end test: Fetch AAPL 10-K, strip HTML, find Item 1A."""

import shutil
from pathlib import Path

# 1. Clear stale cache ------------------------------
cache = Path("data/raw/sec_filings")
if cache.exists():
    for f in cache.glob("*.txt"):
        f.unlink()
    print("Cleared stale cache.")

# 2. Fetch and strip -------------------------------
from src.data_fetchers.sec_edgar import EDGARFetcher

print("Fetching AAPL latest 10-K...")
fetcher = EDGARFetcher()
text = fetcher.get_latest_10k_text("AAPL")
print(f"Clean text length: {len(text):,} chars")

# Check there's no HTML left
if "<div" in text or "<span" in text:
    print("FAILED: HTML still present!")
else:
    print("OK: No raw HTML tags detected.")

# Find Item 1A
import re
m = re.search(r"Item\s+1A", text, re.IGNORECASE)
if m:
    print(f"OK: Found 'Item 1A' at position {m.start()}")
    # Show context
    start = max(0, m.start() - 50)
    end = min(len(text), m.end() + 200)
    print(f"Context:\n{text[start:end][:300]}...")
else:
    print("FAILED: Could not find Item 1A.")
