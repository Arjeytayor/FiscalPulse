#!/usr/bin/env python3
"""
Health check for the FiscalPulse project setup.
Run: python test_fiscalpulse_setup.py
"""

import importlib
import sys
from pathlib import Path


def main():
    ok = True
    print("=" * 70)
    print("FiscalPulse Setup Verification")
    print("=" * 70)

    # ---- File Check ----
    expected_files = [
        "config/settings.py",
        "src/__init__.py",
        "src/data_fetchers/__init__.py",
        "src/nim/__init__.py",
        "src/analysis/__init__.py",
        "src/pipeline/__init__.py",
        "src/dashboard/__init__.py",
        "src/nim/client.py",
        "src/nim/sentiment.py",
        "src/nim/report_qa.py",
        "src/data_fetchers/yahoo_finance.py",
        "src/data_fetchers/newsapi_client.py",
        "src/data_fetchers/fred_client.py",
        "src/analysis/technical.py",
        "src/analysis/fundamentals.py",
        "src/pipeline/daily_report.py",
        "src/dashboard/app.py",
        "src/dashboard/components.py",
        "run.py",
        "requirements.txt",
        ".env.example",
    ]

    print("\n--- File Check ---")
    for f in expected_files:
        p = Path(f)
        if p.exists():
            print(f"  [OK]   {f}")
        else:
            print(f"  [MISS] {f}")
            ok = False

    # ---- Import Check ----
    print("\n--- Import Check ---")
    modules = [
        "config.settings",
        "src.data_fetchers.yahoo_finance",
        "src.nim.client",
        "src.nim.sentiment",
        "src.nim.report_qa",
        "src.analysis.technical",
        "src.pipeline.daily_report",
    ]
    for mod in modules:
        try:
            importlib.import_module(mod)
            print(f"  [OK]   {mod}")
        except Exception as exc:
            print(f"  [ERR]  {mod}: {exc}")
            ok = False

    # ---- Summary ----
    print("\n" + "=" * 70)
    if ok:
        print("All checks PASSED. FiscalPulse is ready to rock!")
    else:
        print("Some files or imports are MISSING. Review the errors above.")
    print("=" * 70)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
