"""
Run the trading dashboard with mock data (no API keys needed).
Usage: python -m scripts.run_demo
"""
import sys
import asyncio
import threading
import logging
import random
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from db.database import init_db
from db.queries import (
    add_to_watchlist, get_watchlist, log_trade, log_ai_call, log_signal,
    get_recent_decisions, get_recent_trades, get_trade_count_today,
    get_ai_call_count_today, remove_from_watchlist,
)
from config.watchlist import DEFAULT_WATCHLIST
from config.settings import API_HOST, API_PORT
from server.ws_manager import WSManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

ws_manager = WSManager()

# Simulated prices
PRICES = {
    "AAPL": 235.50, "MSFT": 445.20, "GOOGL": 185.30, "AMZN": 215.80,
    "NVDA": 138.90, "META": 610.40, "TSLA": 355.10, "SPY": 605.70,
    "QQQ": 530.20, "AMD": 118.60, "NFLX": 990.50, "CRM": 340.80,
    "ORCL": 185.40, "AVGO": 225.30, "COST": 990.10,
}

MOCK_POSITIONS = [
    {"symbol": "AAPL", "qty": 15, "side": "long", "avg_entry": 232.10, "current_price": 235.50,
     "market_value": 3532.50, "unrealized_pl": 51.00, "unrealized_plpc": 0.0147},
    {"symbol": "NVDA", "qty": 25, "side": "long", "avg_entry": 135.20, "current_price": 138.90,
     "market_value": 3472.50, "unrealized_pl": 92.50, "unrealized_plpc": 0.0274},
    {"symbol": "MSFT", "qty": 10, "side": "long", "avg_entry": 442.80, "current_price": 445.20,
     "market_value": 4452.00, "unrealized_pl": 24.00, "unrealized_plpc": 0.0054},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

demo_app = FastAPI(title="Trading Agent Demo", lifespan=lifespan)
demo_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)
demo_app.state.ws_manager = ws_manager


@demo_app.get("/api/account")
def get_account():
    return {
        "equity": 100167.50,
        "cash": 88710.50,
        "buying_power": 88710.50,
        "portfolio_value": 100167.50,
        "daily_pnl": 167.50,
        "daily_pnl_pct": 0.17,
    }


@demo_app.get("/api/positions")
def get_positions():
    # Update current prices from simulation
    for p in MOCK_POSITIONS:
        if p["symbol"] in PRICES:
            p["current_price"] = PRICES[p["symbol"]]
            p["market_value"] = round(p["qty"] * p["current_price"], 2)
            p["unrealized_pl"] = round((p["current_price"] - p["avg_entry"]) * p["qty"], 2)
            p["unrealized_plpc"] = round((p["current_price"] - p["avg_entry"]) / p["avg_entry"], 4)
    return MOCK_POSITIONS


@demo_app.get("/api/decisions")
def get_decisions(limit: int = 50):
    return get_recent_decisions(limit=limit)


@demo_app.get("/api/trades")
def get_trades(limit: int = 100):
    return get_recent_trades(limit=limit)


@demo_app.get("/api/watchlist")
def get_watchlist_route():
    return get_watchlist()


@demo_app.post("/api/watchlist/{symbol}")
def add_watchlist(symbol: str):
    add_to_watchlist(symbol.upper())
    return {"status": "added", "symbol": symbol.upper()}


@demo_app.delete("/api/watchlist/{symbol}")
def remove_watchlist(symbol: str):
    remove_from_watchlist(symbol.upper())
    return {"status": "removed", "symbol": symbol.upper()}


@demo_app.get("/api/safety")
def get_safety_status():
    from config.safety import MAX_DAILY_LOSS_DOLLARS, MAX_TRADES_PER_DAY, MAX_OPEN_POSITIONS, MAX_AI_CALLS_PER_DAY
    return {
        "daily_pnl": 167.50,
        "max_daily_loss": MAX_DAILY_LOSS_DOLLARS,
        "trades_today": get_trade_count_today(),
        "max_trades": MAX_TRADES_PER_DAY,
        "open_positions": len(MOCK_POSITIONS),
        "max_positions": MAX_OPEN_POSITIONS,
        "ai_calls_today": get_ai_call_count_today(),
        "max_ai_calls": MAX_AI_CALLS_PER_DAY,
    }


@demo_app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


def seed_demo_data():
    wl = get_watchlist()
    if not wl:
        for sym in DEFAULT_WATCHLIST:
            add_to_watchlist(sym, "system")

    log_trade("AAPL", "buy", 15, "FILLED", "Strong momentum + volume spike confluence")
    log_trade("NVDA", "buy", 25, "FILLED", "RSI oversold bounce with news catalyst")
    log_trade("MSFT", "buy", 10, "FILLED", "BB lower break mean reversion play")
    log_trade("TSLA", "buy", 8, "REJECTED", "Position size exceeded max limit")

    log_ai_call("opportunity", "AAPL", "Volume 4.2x avg, RSI 32, BB lower break",
        '{"action":"buy","symbol":"AAPL","qty":15,"confidence":0.82,"reasoning":"Confluence of oversold RSI with volume spike suggests institutional accumulation. BB lower break indicates potential mean reversion setup."}', True)
    log_ai_call("opportunity", "NVDA", "News: earnings beat, volume 6x",
        '{"action":"buy","symbol":"NVDA","qty":25,"confidence":0.75,"reasoning":"Earnings beat with strong guidance. Volume confirms institutional interest. Entry on pullback from initial spike."}', True)
    log_ai_call("position_review", "AAPL", "Position +3.2%, momentum fading",
        '{"action":"hold","symbol":"AAPL","qty":0,"confidence":0.65,"reasoning":"Momentum slowing but trend intact. Tighten stop to breakeven, let it ride."}', True)
    log_ai_call("morning_briefing", "", "Daily portfolio review",
        '{"market_outlook":"cautious","outlook_reasoning":"Mixed signals - tech strong but breadth narrowing","risk_level":"moderate"}', True)

    log_signal("AAPL", "volume_spike", "high", "Volume 4.2x average")
    log_signal("AAPL", "rsi_oversold", "medium", "RSI at 32")
    log_signal("NVDA", "news_event", "high", "NVDA beats Q4 earnings estimates")
    log_signal("MSFT", "bb_lower_break", "medium", "Price broke below lower BB")


async def simulate_bars():
    await asyncio.sleep(3)
    logger.info("Starting simulated market data...")
    while True:
        for symbol in PRICES:
            change = random.uniform(-0.5, 0.5)
            PRICES[symbol] = round(PRICES[symbol] + change, 2)
            price = PRICES[symbol]
            bar = {
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "open": round(price - random.uniform(-0.3, 0.3), 2),
                "high": round(price + random.uniform(0, 0.5), 2),
                "low": round(price - random.uniform(0, 0.5), 2),
                "close": price,
                "volume": random.randint(50000, 500000),
            }
            await ws_manager.broadcast("bar", {"symbol": symbol, "bar": bar, "indicators": {
                "rsi_14": round(random.uniform(30, 70), 2),
                "volume_ratio": round(random.uniform(0.5, 3.0), 2),
            }})
        await asyncio.sleep(2)


def start_server():
    uvicorn.run(demo_app, host=API_HOST, port=int(API_PORT), log_level="info")


async def main():
    init_db()
    seed_demo_data()
    logger.info("Demo data seeded")
    logger.info(f"Starting demo server on {API_HOST}:{API_PORT}...")
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    await simulate_bars()


if __name__ == "__main__":
    asyncio.run(main())
