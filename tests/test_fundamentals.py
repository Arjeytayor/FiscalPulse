"""Tests for src/analysis/fundamentals.py."""
import pandas as pd
import pytest

from src.analysis.fundamentals import calculate_pe_percentile, score_fundamentals, rank_stocks


class TestCalculatePePercentile:
    def test_cheapest_stock_scores_zero_percentile(self):
        assert calculate_pe_percentile(5, [10, 15, 20, 25]) == 0.0

    def test_most_expensive_stock_scores_max_percentile(self):
        assert calculate_pe_percentile(30, [10, 15, 20, 25]) == 100.0

    def test_mid_pack_stock(self):
        assert calculate_pe_percentile(17, [10, 15, 20, 25]) == 50.0  # beats 2 of 4

    def test_empty_peer_list_returns_neutral_50(self):
        assert calculate_pe_percentile(15, []) == 50.0

    def test_ignores_invalid_peer_values(self):
        # None and non-positive PEs should be filtered out before ranking
        assert calculate_pe_percentile(10, [None, -5, 0, 20]) == 0.0


class TestScoreFundamentals:
    def test_excellent_fundamentals_score_high(self):
        metrics = {"pe_trailing": 10, "roe": 0.30, "profit_margin": 0.25,
                   "revenue_growth": 0.30, "debt_to_equity": 0.1}
        assert score_fundamentals(metrics) > 85

    def test_terrible_fundamentals_score_low(self):
        metrics = {"pe_trailing": 45, "roe": -0.05, "profit_margin": -0.10,
                   "revenue_growth": -0.10, "debt_to_equity": 3.0}
        assert score_fundamentals(metrics) < 10

    def test_mediocre_fundamentals_score_in_between(self):
        excellent = {"pe_trailing": 10, "roe": 0.30, "profit_margin": 0.25,
                     "revenue_growth": 0.30, "debt_to_equity": 0.1}
        mediocre = {"pe_trailing": 20, "roe": 0.10, "profit_margin": 0.08,
                    "revenue_growth": 0.03, "debt_to_equity": 1.0}
        terrible = {"pe_trailing": 45, "roe": -0.05, "profit_margin": -0.10,
                    "revenue_growth": -0.10, "debt_to_equity": 3.0}
        assert score_fundamentals(terrible) < score_fundamentals(mediocre) < score_fundamentals(excellent)

    def test_score_always_within_0_to_100(self):
        extreme = {"pe_trailing": 1000, "roe": 5.0, "profit_margin": 5.0,
                   "revenue_growth": 5.0, "debt_to_equity": -1.0}
        score = score_fundamentals(extreme)
        assert 0.0 <= score <= 100.0

    def test_missing_metrics_are_skipped_not_penalised(self):
        # Only revenue_growth provided, at the ceiling -> should score near 100
        # for the fraction of weight that's actually present.
        score = score_fundamentals({"revenue_growth": 0.30})
        assert score == 100.0

    def test_no_recognised_metrics_returns_neutral_50(self):
        assert score_fundamentals({}) == 50.0

    def test_custom_weights_are_respected(self):
        metrics = {"pe_trailing": 45, "revenue_growth": 0.30}  # cheap PE bad, growth great
        pe_heavy = score_fundamentals(metrics, weights={"pe_trailing": 0.9, "revenue_growth": 0.1})
        growth_heavy = score_fundamentals(metrics, weights={"pe_trailing": 0.1, "revenue_growth": 0.9})
        assert growth_heavy > pe_heavy


class TestRankStocks:
    def test_sorts_ascending_by_given_column(self):
        df = pd.DataFrame({"ticker": ["A", "B", "C"], "pe_trailing": [30, 10, 20]})
        ranked = rank_stocks(df, sort_by="pe_trailing")
        assert list(ranked["ticker"]) == ["B", "C", "A"]

    def test_missing_column_returns_dataframe_unchanged(self):
        df = pd.DataFrame({"ticker": ["A", "B"], "pe_trailing": [30, 10]})
        result = rank_stocks(df, sort_by="nonexistent_column")
        assert list(result["ticker"]) == ["A", "B"]
