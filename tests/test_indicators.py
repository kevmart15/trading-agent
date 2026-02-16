"""Tests for technical indicator engine."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from data.indicators import IndicatorEngine


@pytest.fixture
def engine():
    return IndicatorEngine()


def make_bars(n=50, base_price=100.0):
    """Generate n synthetic OHLCV bars."""
    import random
    random.seed(42)
    bars = []
    price = base_price
    for i in range(n):
        change = random.uniform(-2, 2)
        o = price
        c = price + change
        h = max(o, c) + random.uniform(0, 1)
        l = min(o, c) - random.uniform(0, 1)
        v = random.randint(100000, 500000)
        bars.append({
            "timestamp": f"2026-01-{(i+1):02d}T10:00:00",
            "open": round(o, 2),
            "high": round(h, 2),
            "low": round(l, 2),
            "close": round(c, 2),
            "volume": v,
        })
        price = c
    return bars


def test_returns_empty_for_insufficient_data(engine):
    bars = make_bars(10)
    result = engine.compute("TEST", bars)
    assert result == {}


def test_computes_rsi(engine):
    bars = make_bars(50)
    result = engine.compute("TEST", bars)
    assert "rsi_14" in result
    assert 0 <= result["rsi_14"] <= 100


def test_computes_macd(engine):
    bars = make_bars(50)
    result = engine.compute("TEST", bars)
    assert "macd" in result
    assert "macd_signal" in result
    assert "macd_hist" in result


def test_computes_bollinger_bands(engine):
    bars = make_bars(50)
    result = engine.compute("TEST", bars)
    assert "bb_upper" in result
    assert "bb_mid" in result
    assert "bb_lower" in result
    assert result["bb_lower"] < result["bb_mid"] < result["bb_upper"]


def test_computes_sma(engine):
    bars = make_bars(50)
    result = engine.compute("TEST", bars)
    assert "sma_20" in result
    assert "sma_50" in result


def test_computes_volume_ratio(engine):
    bars = make_bars(50)
    result = engine.compute("TEST", bars)
    assert "volume_ratio" in result
    assert result["volume_ratio"] > 0


def test_computes_atr(engine):
    bars = make_bars(50)
    result = engine.compute("TEST", bars)
    assert "atr_14" in result
    assert result["atr_14"] > 0
