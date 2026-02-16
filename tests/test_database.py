"""Tests for database layer."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import sqlite3
import pytest
from unittest.mock import patch
from db.database import get_connection, init_db
from db import queries


@pytest.fixture(autouse=True)
def use_temp_db(tmp_path):
    db_path = tmp_path / "test.db"
    with patch("db.database.DB_PATH", db_path), \
         patch("db.queries.get_connection", lambda: _conn(db_path)):
        init_db()
        yield


def _conn(path):
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def test_watchlist_crud():
    queries.add_to_watchlist("AAPL", "test")
    queries.add_to_watchlist("MSFT", "test")
    wl = queries.get_watchlist()
    symbols = [w["symbol"] for w in wl]
    assert "AAPL" in symbols
    assert "MSFT" in symbols

    queries.remove_from_watchlist("AAPL")
    wl = queries.get_watchlist()
    symbols = [w["symbol"] for w in wl]
    assert "AAPL" not in symbols
    assert "MSFT" in symbols


def test_watchlist_duplicate():
    queries.add_to_watchlist("AAPL", "test")
    queries.add_to_watchlist("AAPL", "test")  # Should not raise
    wl = queries.get_watchlist()
    aapl_count = sum(1 for w in wl if w["symbol"] == "AAPL")
    assert aapl_count == 1


def test_log_trade():
    trade_id = queries.log_trade("AAPL", "buy", 10.0, "SUBMITTED", "test trade")
    assert trade_id > 0

    trades = queries.get_recent_trades("AAPL")
    assert len(trades) == 1
    assert trades[0]["symbol"] == "AAPL"
    assert trades[0]["qty"] == 10.0


def test_trade_count_today():
    queries.log_trade("AAPL", "buy", 5.0, "SUBMITTED")
    queries.log_trade("MSFT", "sell", 3.0, "FILLED")
    queries.log_trade("GOOGL", "buy", 1.0, "REJECTED")  # Rejected don't count
    assert queries.get_trade_count_today() == 2


def test_ai_call_logging():
    dec_id = queries.log_ai_call("opportunity", "AAPL", "test prompt", '{"action":"buy"}', True)
    assert dec_id > 0

    decisions = queries.get_recent_decisions("AAPL")
    assert len(decisions) == 1
    assert decisions[0]["symbol"] == "AAPL"

    assert queries.get_ai_call_count_today() == 1


def test_signal_logging():
    sig_id = queries.log_signal("AAPL", "volume_spike", "high", "Volume 5x average")
    assert sig_id > 0
