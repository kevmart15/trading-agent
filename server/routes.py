from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from broker.position_tracker import PositionTracker
from db.queries import (
    get_recent_decisions, get_recent_trades, get_watchlist,
    add_to_watchlist, remove_from_watchlist,
)
from server.ws_manager import WSManager

router = APIRouter()
tracker = PositionTracker()


@router.get("/api/account")
def get_account():
    return tracker.get_account_summary()


@router.get("/api/positions")
def get_positions():
    return tracker.get_all_positions()


@router.get("/api/decisions")
def get_decisions(limit: int = 50):
    return get_recent_decisions(limit=limit)


@router.get("/api/trades")
def get_trades(limit: int = 100):
    return get_recent_trades(limit=limit)


@router.get("/api/watchlist")
def get_watchlist_route():
    return get_watchlist()


@router.post("/api/watchlist/{symbol}")
def add_watchlist(symbol: str):
    add_to_watchlist(symbol.upper())
    return {"status": "added", "symbol": symbol.upper()}


@router.delete("/api/watchlist/{symbol}")
def remove_watchlist(symbol: str):
    remove_from_watchlist(symbol.upper())
    return {"status": "removed", "symbol": symbol.upper()}


@router.get("/api/safety")
def get_safety_status():
    from config.safety import (
        MAX_DAILY_LOSS_DOLLARS, MAX_TRADES_PER_DAY,
        MAX_OPEN_POSITIONS, MAX_AI_CALLS_PER_DAY,
    )
    from db.queries import get_trade_count_today, get_ai_call_count_today
    acct = tracker.get_account_summary()
    positions = tracker.get_all_positions()
    return {
        "daily_pnl": acct["daily_pnl"],
        "max_daily_loss": MAX_DAILY_LOSS_DOLLARS,
        "trades_today": get_trade_count_today(),
        "max_trades": MAX_TRADES_PER_DAY,
        "open_positions": len(positions),
        "max_positions": MAX_OPEN_POSITIONS,
        "ai_calls_today": get_ai_call_count_today(),
        "max_ai_calls": MAX_AI_CALLS_PER_DAY,
    }


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    manager: WSManager = websocket.app.state.ws_manager
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
