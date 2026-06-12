#!/usr/bin/env python3
"""Debug script: inspect AAPL 10-K structure from SEC EDGAR."""

import re
import sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))

# 1. Search for AAPL 10-K filings
print("[1] Searching EDGAR for AAPL 10-K...")
url = "https://www.sec.gov/cgi-bin/browse-edgar"
headers = {"User-Agent": "FiscalPulse (test@test.com)"}
params = {
    "action": "getcompany",
    "CIK": "AAPL",
    "type": "10-K",
    "owner": "exclude",
    "count": "1",
    "output": "atom",
}
resp = requests.get(url, params=params, headers=headers, timeout=30)
print(f"    Search status: {resp.status_code}")

# Parse Atom to get index href
import xml.etree.ElementTree as ET

try:
    root = ET.fromstring(resp.text)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    link_elem = root.find(".//a:link", ns)
    if link_elem is not None:
        index_href = link_elem.get("href", "").strip()
        if not index_href.startswith("http"):
            index_href = "https://www.sec.gov" + index_href
        print(f"    Index href: {index_href}")
    else:
        print("    No link found in Atom feed")
except Exception as exc:
    print(f"    Error parsing Atom: {exc}")
    exit(1)

# 2. Fetch index page
print("\n[2] Fetching index page...")
id_resp = requests.get(index_href, headers=headers, timeout=30)
print(f"    Index page status: {id_resp.status_code}")

# Look for .txt links
txt_links = re.findall(r'href="([^"]+\.txt)"', id_resp.text)
print(f"    Found {len(txt_links)} .txt links:")
for l in txt_links[:5]:
    print(f"      - {l}")

# 3. Fetch the first .txt filing
if txt_links:
    print("\n[3] Fetching filing text...")
    txt_href = txt_links[0]
    if not txt_href.startswith("http"):
        base = index_href.rsplit("/", 1)[0]
        txt_href = f"{base}/{txt_href}" if "/" not in txt_href else "https://www.sec.gov" + txt_href if txt_href.startswith("/") else base + "/" + txt_href

    # Better URL resolution
    if txt_href.startswith("/"):
        txt_url = "https://www.sec.gov" + txt_href
    elif not txt_href.startswith("http"):
        base = index_href.rsplit("/", 1)[0]
        txt_url = base + "/" + txt_href
    else:
        txt_url = txt_href

    print(f"    .txt URL: {txt_url}")
    txt_resp = requests.get(txt_url, headers=headers, timeout=60)
    print(f"    .txt status: {txt_resp.status_code}")

    if txt_resp.status_code == 200:
        text = txt_resp.text
        print(f"    Downloaded: {len(text):,} chars")

        # Find "ITEM 1A" in the text
        item1a_patterns = [
            r"ITEM\s+1A\.?\s+RISK\s+FACTORS",
            r"Item\s+1A\.\s+Risk\s+Factors",
            r"ITEM\s+1A\s*\.",
        ]
        for pattern in item1a_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                print(f"    Found 'Item 1A' at position {match.start()} with pattern: {pattern[:40]}...")
                # Show surrounding text
                start = max(0, match.start() - 200)
                end = min(len(text), match.end() + 200)
                print(f"    Context: ...{text[start:end]}...")
                break
        else:
            print("    Could not find 'Item 1A' in the text.")
            # Show a snippet from the beginning
            print(f"    First 500 chars: {text[:500]}")
    else:
        print(f"    Failed to fetch .txt: {txt_resp.status_code}")
else:
    print("    No .txt links found!")

print("\n[Done]")
