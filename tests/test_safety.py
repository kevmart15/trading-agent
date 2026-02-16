"""Tests for safety guard."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from unittest.mock import MagicMock, patch
from safety.guard import SafetyGuard


def make_mock_client(equity=100000, last_equity=100000, positions=None):
    client = MagicMock()
    acct = MagicMock()
    acct.equity = str(equity)
    acct.last_equity = str(last_equity)
    client.get_account.return_value = acct
    client.get_all_positions.return_value = positions or []
    return client


@patch("safety.guard.get_trade_count_today", return_value=0)
@patch("safety.guard.get_last_trade_time", return_value=None)
def test_allows_valid_trade(mock_ltt, mock_tc):
    guard = SafetyGuard(make_mock_client())
    result = guard.pre_trade_check("AAPL", "buy", 10, "market", None)
    assert result["allowed"] is True


@patch("safety.guard.get_trade_count_today", return_value=0)
@patch("safety.guard.get_last_trade_time", return_value=None)
def test_rejects_invalid_order_type(mock_ltt, mock_tc):
    guard = SafetyGuard(make_mock_client())
    result = guard.pre_trade_check("AAPL", "buy", 10, "stop_limit", None)
    assert result["allowed"] is False
    assert "not allowed" in result["reason"]


@patch("safety.guard.get_trade_count_today", return_value=0)
@patch("safety.guard.get_last_trade_time", return_value=None)
def test_rejects_below_circuit_breaker(mock_ltt, mock_tc):
    guard = SafetyGuard(make_mock_client(equity=15000))
    result = guard.pre_trade_check("AAPL", "buy", 10, "market", None)
    assert result["allowed"] is False
    assert "circuit breaker" in result["reason"]


@patch("safety.guard.get_trade_count_today", return_value=0)
@patch("safety.guard.get_last_trade_time", return_value=None)
def test_rejects_daily_loss_exceeded(mock_ltt, mock_tc):
    guard = SafetyGuard(make_mock_client(equity=99400, last_equity=100000))
    result = guard.pre_trade_check("AAPL", "buy", 10, "market", None)
    assert result["allowed"] is False
    assert "Daily loss" in result["reason"]


@patch("safety.guard.get_trade_count_today", return_value=20)
@patch("safety.guard.get_last_trade_time", return_value=None)
def test_rejects_max_trades(mock_ltt, mock_tc):
    guard = SafetyGuard(make_mock_client())
    result = guard.pre_trade_check("AAPL", "buy", 10, "market", None)
    assert result["allowed"] is False
    assert "Trade count" in result["reason"]


@patch("safety.guard.get_trade_count_today", return_value=0)
@patch("safety.guard.get_last_trade_time", return_value=None)
def test_rejects_max_positions(mock_ltt, mock_tc):
    positions = [MagicMock(symbol=f"SYM{i}") for i in range(10)]
    guard = SafetyGuard(make_mock_client(positions=positions))
    result = guard.pre_trade_check("NEWSTOCK", "buy", 10, "market", None)
    assert result["allowed"] is False
    assert "max" in result["reason"].lower()


@patch("safety.guard.get_trade_count_today", return_value=0)
@patch("safety.guard.get_last_trade_time", return_value=None)
def test_rejects_oversized_position(mock_ltt, mock_tc):
    guard = SafetyGuard(make_mock_client())
    # 100 shares at $100 = $10,000, exceeds $5,000 max
    result = guard.pre_trade_check("AAPL", "buy", 100, "limit", 100.0)
    assert result["allowed"] is False
    assert "Position size" in result["reason"]


@patch("safety.guard.get_trade_count_today", return_value=0)
def test_rejects_trade_too_soon(mock_tc):
    import time
    with patch("safety.guard.get_last_trade_time", return_value=time.time() - 10):
        guard = SafetyGuard(make_mock_client())
        result = guard.pre_trade_check("AAPL", "buy", 10, "market", None)
        assert result["allowed"] is False
        assert "since last" in result["reason"]
