CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    side TEXT NOT NULL CHECK (side IN ('buy', 'sell')),
    qty REAL NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('SUBMITTED', 'FILLED', 'REJECTED', 'CANCELLED', 'PARTIAL')),
    reason TEXT DEFAULT '',
    order_type TEXT DEFAULT 'market',
    limit_price REAL,
    fill_price REAL,
    fill_qty REAL,
    ai_decision_id INTEGER REFERENCES ai_decisions(id),
    alpaca_order_id TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS ai_decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_type TEXT NOT NULL CHECK (call_type IN ('opportunity', 'position_review', 'morning_briefing', 'manual')),
    symbol TEXT DEFAULT '',
    prompt_summary TEXT NOT NULL,
    response_json TEXT NOT NULL,
    action TEXT DEFAULT '',
    reasoning TEXT DEFAULT '',
    confidence REAL DEFAULT 0,
    success INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL UNIQUE,
    added_at TEXT NOT NULL DEFAULT (datetime('now')),
    added_by TEXT DEFAULT 'system',
    notes TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    signal_type TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('low', 'medium', 'high')),
    detail TEXT DEFAULT '',
    indicators_json TEXT DEFAULT '{}',
    triggered_ai_call INTEGER NOT NULL DEFAULT 0,
    ai_decision_id INTEGER REFERENCES ai_decisions(id),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS bar_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    open REAL NOT NULL,
    high REAL NOT NULL,
    low REAL NOT NULL,
    close REAL NOT NULL,
    volume INTEGER NOT NULL,
    vwap REAL,
    UNIQUE(symbol, timestamp)
);

CREATE TABLE IF NOT EXISTS daily_summary (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL UNIQUE,
    starting_equity REAL NOT NULL,
    ending_equity REAL NOT NULL,
    daily_pnl REAL NOT NULL,
    daily_pnl_pct REAL NOT NULL,
    trades_count INTEGER NOT NULL DEFAULT 0,
    ai_calls_count INTEGER NOT NULL DEFAULT 0,
    signals_count INTEGER NOT NULL DEFAULT 0,
    notes TEXT DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol);
CREATE INDEX IF NOT EXISTS idx_trades_created ON trades(created_at);
CREATE INDEX IF NOT EXISTS idx_decisions_symbol ON ai_decisions(symbol);
CREATE INDEX IF NOT EXISTS idx_decisions_created ON ai_decisions(created_at);
CREATE INDEX IF NOT EXISTS idx_signals_symbol ON signals(symbol);
CREATE INDEX IF NOT EXISTS idx_signals_created ON signals(created_at);
CREATE INDEX IF NOT EXISTS idx_bar_cache_symbol ON bar_cache(symbol, timestamp);
