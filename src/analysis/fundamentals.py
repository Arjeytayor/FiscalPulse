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


# Bounds used to map each raw metric onto a comparable 0 (worst) - 1 (best)
# scale before weighting. Without this, a raw PE ratio (typically 10-40)
# swamps decimal metrics like ROE (typically 0.05-0.30), so the composite
# score ends up driven almost entirely by PE regardless of weighting.
_PE_CEILING = 50.0          # PE >= this scores 0 (lower is better)
_DEBT_EQUITY_CEILING = 3.0  # D/E >= this scores 0 (lower is better)
_GROWTH_CEILING = 0.30      # ROE / margin / growth >= this scores 1 (higher is better)

_LOWER_IS_BETTER = {"pe_trailing": _PE_CEILING, "debt_to_equity": _DEBT_EQUITY_CEILING}
_HIGHER_IS_BETTER = {"roe": _GROWTH_CEILING, "profit_margin": _GROWTH_CEILING, "revenue_growth": _GROWTH_CEILING}


def _normalise_metric(key: str, value: float) -> float:
    """Map a raw metric onto a 0 (worst) - 1 (best) scale."""
    if key in _LOWER_IS_BETTER:
        ceiling = _LOWER_IS_BETTER[key]
        return min(max((ceiling - value) / ceiling, 0.0), 1.0)
    if key in _HIGHER_IS_BETTER:
        ceiling = _HIGHER_IS_BETTER[key]
        return min(max(value / ceiling, 0.0), 1.0)
    # Unknown metric: assume it's already on a comparable 0-1 scale.
    return min(max(value, 0.0), 1.0)


def score_fundamentals(metrics: Dict, weights: Dict = None) -> float:
    """
    Compute a composite fundamental score (0-100).
    Higher = better. Each metric is normalised onto a comparable 0-1 scale
    before weighting, so no single metric's raw magnitude dominates the rest.
    """
    default_weights = {
        "pe_trailing": 0.15,
        "roe": 0.25,
        "profit_margin": 0.20,
        "revenue_growth": 0.25,
        "debt_to_equity": 0.15,
    }
    w = weights or default_weights

    score = 0.0
    total_weight = 0.0

    for key, weight in w.items():
        value = metrics.get(key)
        if value is None:
            continue
        score += _normalise_metric(key, value) * abs(weight)
        total_weight += abs(weight)

    if total_weight == 0:
        return 50.0

    return round((score / total_weight) * 100, 2)


def rank_stocks(df: pd.DataFrame, sort_by: str = "pe_trailing") -> pd.DataFrame:
    """
    Rank a DataFrame of stocks by a given column.
    """
    if sort_by not in df.columns:
        return df
    return df.sort_values(sort_by, ascending=True)
