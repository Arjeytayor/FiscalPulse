"""
FiscalPulse - Fundamental Analysis Utilities
============================================
Helper functions for scoring and ranking stocks by fundamentals.
"""

from typing import Dict, List
import pandas as pd


def calculate_pe_percentile(current_pe: float, industry_pes: List[float]) -> float:
    """
    Calculate what percentile a stock's PE is within its industry.
    Lower percentile = cheaper relative to peers.
    """
    industry_pes = [p for p in industry_pes if p is not None and p > 0]
    if not industry_pes:
        return 50.0

    count = sum(1 for p in industry_pes if p < current_pe)
    return (count / len(industry_pes)) * 100.0


def score_fundamentals(metrics: Dict, weights: Dict = None) -> float:
    """
    Compute a composite fundamental score (0-100).
    Higher = better.
    """
    default_weights = {
        "pe_trailing": -0.15,
        "roe": 0.25,
        "profit_margin": 0.20,
        "revenue_growth": 0.25,
        "debt_to_equity": -0.15,
    }
    w = weights or default_weights

    score = 0.0
    total_weight = 0.0

    for key, weight in w.items():
        value = metrics.get(key)
        if value is None:
            continue
        score += value * weight
        total_weight += abs(weight)

    if total_weight == 0:
        return 50.0

    # Normalise to roughly 0-100
    normalised = (score / total_weight) * 100
    return min(max(normalised, 0), 100)


def rank_stocks(df: pd.DataFrame, sort_by: str = "pe_trailing") -> pd.DataFrame:
    """
    Rank a DataFrame of stocks by a given column.
    """
    if sort_by not in df.columns:
        return df
    return df.sort_values(sort_by, ascending=True)
