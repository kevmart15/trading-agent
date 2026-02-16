import json
from datetime import datetime
from db.database import get_connection


def log_trade(
    symbol: str,
    side: str,
    qty: float,
    status: str,
    reason: str = "",
    ai_decision_id: int | None = None,
    alpaca_order_id: str | None = None,
) -> int:
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO trades (symbol, side, qty, status, reason, ai_decision_id, alpaca_order_id)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (symbol, side, qty, status, reason, ai_decision_id, alpaca_order_id),
    )
    conn.commit()
    trade_id = cursor.lastrowid
    conn.close()
    return trade_id


def update_trade_fill(trade_id: int, fill_price: float, fill_qty: float, status: str = "FILLED"):
    conn = get_connection()
    conn.execute(
        """UPDATE trades SET fill_price=?, fill_qty=?, status=?, updated_at=datetime('now')
           WHERE id=?""",
        (fill_price, fill_qty, status, trade_id),
    )
    conn.commit()
    conn.close()


def get_trade_count_today() -> int:
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) as cnt FROM trades WHERE date(created_at)=date('now') AND status != 'REJECTED'",
    ).fetchone()
    conn.close()
    return row["cnt"]


def get_last_trade_time(symbol: str) -> float | None:
    conn = get_connection()
    row = conn.execute(
        "SELECT created_at FROM trades WHERE symbol=? ORDER BY created_at DESC LIMIT 1",
        (symbol,),
    ).fetchone()
    conn.close()
    if row is None:
        return None
    dt = datetime.fromisoformat(row["created_at"])
    return dt.timestamp()


def log_ai_call(
    call_type: str,
    symbol: str,
    prompt_summary: str,
    response_text: str,
    success: bool,
) -> int:
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO ai_decisions (call_type, symbol, prompt_summary, response_json, success)
           VALUES (?, ?, ?, ?, ?)""",
        (call_type, symbol, prompt_summary, response_text, int(success)),
    )
    conn.commit()
    decision_id = cursor.lastrowid
    conn.close()
    return decision_id


def update_ai_decision(decision_id: int, action: str, reasoning: str, confidence: float):
    conn = get_connection()
    conn.execute(
        "UPDATE ai_decisions SET action=?, reasoning=?, confidence=? WHERE id=?",
        (action, reasoning, confidence, decision_id),
    )
    conn.commit()
    conn.close()


def get_ai_call_count_today() -> int:
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) as cnt FROM ai_decisions WHERE date(created_at)=date('now')",
    ).fetchone()
    conn.close()
    return row["cnt"]


def get_recent_decisions(symbol: str = "", limit: int = 10) -> list[dict]:
    conn = get_connection()
    if symbol:
        rows = conn.execute(
            "SELECT * FROM ai_decisions WHERE symbol=? ORDER BY created_at DESC LIMIT ?",
            (symbol, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM ai_decisions ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_trades(symbol: str = "", limit: int = 20) -> list[dict]:
    conn = get_connection()
    if symbol:
        rows = conn.execute(
            "SELECT * FROM trades WHERE symbol=? ORDER BY created_at DESC LIMIT ?",
            (symbol, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM trades ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_watchlist() -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM watchlist ORDER BY symbol").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_to_watchlist(symbol: str, added_by: str = "user"):
    conn = get_connection()
    conn.execute(
        "INSERT OR IGNORE INTO watchlist (symbol, added_by) VALUES (?, ?)",
        (symbol, added_by),
    )
    conn.commit()
    conn.close()


def remove_from_watchlist(symbol: str):
    conn = get_connection()
    conn.execute("DELETE FROM watchlist WHERE symbol=?", (symbol,))
    conn.commit()
    conn.close()


def log_signal(
    symbol: str,
    signal_type: str,
    severity: str,
    detail: str,
    indicators_json: str = "{}",
    triggered_ai: bool = False,
    ai_decision_id: int | None = None,
) -> int:
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO signals (symbol, signal_type, severity, detail,
           indicators_json, triggered_ai_call, ai_decision_id)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (symbol, signal_type, severity, detail, indicators_json,
         int(triggered_ai), ai_decision_id),
    )
    conn.commit()
    signal_id = cursor.lastrowid
    conn.close()
    return signal_id
