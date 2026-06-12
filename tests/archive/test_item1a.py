#!/usr/bin/env python3
"""Quick test: Can we find Item 1A after HTML stripping?"""
from src.data_fetchers.sec_edgar import EDGARFetcher

fetcher = EDGARFetcher()
text = fetcher.get_latest_10k_text("AAPL")
print(f"Text length after strip: {len(text):,} chars")

import re
m = re.search(r"Item\s+1A", text, re.IGNORECASE)
if m:
    start = max(0, m.start() - 100)
    end = min(len(text), m.end() + 300)
    print(f"\nFound 'Item 1A' at {m.start()}:")
    print(text[start:end])
else:
    print("\nCould not find Item 1A.")
    print(text[:1000])
