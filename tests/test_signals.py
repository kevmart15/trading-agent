"""Tests for signal detection."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from signals.volume import check_volume_signals
from signals.price import check_price_signals
from signals.momentum import check_momentum_signals
from signals.detector import SignalDetector


def test_volume_spike_medium():
    signals = check_volume_signals("AAPL", {"close": 150}, {"volume_ratio": 3.5})
    assert len(signals) == 1
    assert signals[0]["severity"] == "medium"
    assert signals[0]["type"] == "volume_spike"


def test_volume_spike_high():
    signals = check_volume_signals("AAPL", {"close": 150}, {"volume_ratio": 6.0})
    assert len(signals) == 1
    assert signals[0]["severity"] == "high"


def test_no_volume_signal_below_threshold():
    signals = check_volume_signals("AAPL", {"close": 150}, {"volume_ratio": 2.5})
    assert len(signals) == 0


def test_no_volume_signal_missing_data():
    signals = check_volume_signals("AAPL", {"close": 150}, {})
    assert len(signals) == 0


def test_bb_upper_break():
    signals = check_price_signals("AAPL", {"close": 160}, {"bb_upper": 155, "bb_lower": 140, "sma_20": 150}, [])
    types = [s["type"] for s in signals]
    assert "bb_upper_break" in types


def test_bb_lower_break():
    signals = check_price_signals("AAPL", {"close": 135}, {"bb_upper": 155, "bb_lower": 140, "sma_20": 150}, [])
    types = [s["type"] for s in signals]
    assert "bb_lower_break" in types


def test_20_bar_high_breakout():
    bars = [{"high": 100 + i, "low": 90 + i, "close": 95 + i} for i in range(20)]
    bars[-1]["close"] = 200  # Breakout
    signals = check_price_signals("AAPL", bars[-1], {}, bars)
    types = [s["type"] for s in signals]
    assert "high_breakout_20" in types


def test_rsi_overbought():
    signals = check_momentum_signals("AAPL", {"close": 150}, {"rsi_14": 80})
    assert len(signals) == 1
    assert signals[0]["type"] == "rsi_overbought"


def test_rsi_oversold():
    signals = check_momentum_signals("AAPL", {"close": 150}, {"rsi_14": 20})
    assert len(signals) == 1
    assert signals[0]["type"] == "rsi_oversold"


def test_rsi_normal_no_signal():
    signals = check_momentum_signals("AAPL", {"close": 150}, {"rsi_14": 50})
    rsi_signals = [s for s in signals if "rsi" in s["type"]]
    assert len(rsi_signals) == 0


def test_detector_combines_all():
    detector = SignalDetector()
    bar = {"close": 200, "high": 201, "low": 199}
    indicators = {"volume_ratio": 6.0, "rsi_14": 80, "bb_upper": 195, "bb_lower": 170}
    bars = [{"high": 100 + i, "low": 90 + i, "close": 95 + i} for i in range(20)]
    bars[-1] = bar
    signals = detector.check("AAPL", bar, indicators, bars)
    assert len(signals) >= 2  # At least volume + RSI
