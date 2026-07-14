"""Tests for src/analysis/technical.py."""
import numpy as np
import pandas as pd
import pytest

from src.analysis.technical import TechnicalAnalyzer


class TestAddMovingAverages:
    def test_computes_correct_sma(self):
        df = pd.DataFrame({"Close": [10, 12, 14, 16, 18]})
        ta = TechnicalAnalyzer(df).add_moving_averages(windows=(2,))
        assert ta.df["SMA_2"].iloc[-1] == 17.0  # mean(16, 18)

    def test_chaining_returns_self(self):
        df = pd.DataFrame({"Close": [10, 12, 14]})
        ta = TechnicalAnalyzer(df)
        result = ta.add_moving_averages(windows=(2,))
        assert result is ta


class TestAddRsi:
    def test_pure_uptrend_hits_100(self):
        df = pd.DataFrame({"Close": list(range(1, 21))})  # strictly increasing
        ta = TechnicalAnalyzer(df).add_rsi(period=14)
        assert ta.df["RSI"].iloc[-1] == 100.0

    def test_pure_downtrend_hits_0(self):
        df = pd.DataFrame({"Close": list(range(20, 0, -1))})  # strictly decreasing
        ta = TechnicalAnalyzer(df).add_rsi(period=14)
        assert ta.df["RSI"].iloc[-1] == 0.0


class TestAddMacd:
    def test_strong_uptrend_gives_positive_macd(self):
        df = pd.DataFrame({"Close": list(range(1, 41))})
        ta = TechnicalAnalyzer(df).add_macd()
        assert ta.df["MACD"].iloc[-1] > 0
        assert ta.df["MACD_Hist"].iloc[-1] == pytest.approx(
            ta.df["MACD"].iloc[-1] - ta.df["MACD_Signal"].iloc[-1]
        )

    def test_strong_downtrend_gives_negative_macd(self):
        df = pd.DataFrame({"Close": list(range(40, 0, -1))})
        ta = TechnicalAnalyzer(df).add_macd()
        assert ta.df["MACD"].iloc[-1] < 0


class TestAddBollinger:
    def test_bands_ordered_when_price_varies(self):
        df = pd.DataFrame({"Close": list(range(1, 25))})
        ta = TechnicalAnalyzer(df).add_bollinger(window=20)
        last = ta.df.iloc[-1]
        assert last["BB_Upper"] > last["BB_Mid"] > last["BB_Lower"]

    def test_bands_collapse_when_price_constant(self):
        df = pd.DataFrame({"Close": [50.0] * 25})
        ta = TechnicalAnalyzer(df).add_bollinger(window=20)
        last = ta.df.iloc[-1]
        assert last["BB_Upper"] == last["BB_Mid"] == last["BB_Lower"] == 50.0


def _summary_df(price=100.0, sma_20=np.nan, sma_50=np.nan, rsi=np.nan, macd=np.nan,
                 bb_upper=np.nan, bb_lower=np.nan):
    return pd.DataFrame({
        "Close": [price],
        "SMA_20": [sma_20],
        "SMA_50": [sma_50],
        "RSI": [rsi],
        "MACD": [macd],
        "BB_Upper": [bb_upper],
        "BB_Lower": [bb_lower],
    })


class TestGetSummary:
    def test_bb_position_upper_when_price_above_band(self):
        df = _summary_df(price=110, bb_upper=105, bb_lower=95)
        summary = TechnicalAnalyzer(df).get_summary()
        assert summary["bb_position"] == "Upper"

    def test_bb_position_lower_when_price_below_band(self):
        df = _summary_df(price=90, bb_upper=105, bb_lower=95)
        summary = TechnicalAnalyzer(df).get_summary()
        assert summary["bb_position"] == "Lower"

    def test_bb_position_middle_when_price_within_band(self):
        df = _summary_df(price=100, bb_upper=105, bb_lower=95)
        summary = TechnicalAnalyzer(df).get_summary()
        assert summary["bb_position"] == "Middle"

    def test_bb_position_na_when_bands_missing(self):
        df = _summary_df(price=100)
        summary = TechnicalAnalyzer(df).get_summary()
        assert summary["bb_position"] == "N/A"

    def test_rounds_values_correctly(self):
        df = _summary_df(price=123.456, sma_20=100.111, rsi=55.567, macd=0.12345, bb_upper=105, bb_lower=95)
        summary = TechnicalAnalyzer(df).get_summary()
        assert summary["price"] == 123.46
        assert summary["sma_20"] == 100.11
        assert summary["rsi"] == 55.6
        assert summary["macd"] == 0.123
