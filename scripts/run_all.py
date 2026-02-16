"""
Master launcher for the trading agent system.
Usage: python -m scripts.run_all
"""
import asyncio
import threading
import logging
import time
from collections import defaultdict

import uvicorn

from db.database import init_db
from db.queries import get_watchlist, add_to_watchlist, log_signal
from config.watchlist import DEFAULT_WATCHLIST
from config.settings import API_HOST, API_PORT
from server.app import app, ws_manager
from data.stream import DataStreamer
from ai.caller import ClaudeCaller
from ai.prompts import opportunity_prompt, position_review_prompt
from ai.context_builder import ContextBuilder
from ai.decision_parser import parse_opportunity_decision, parse_position_decision
from broker.order_manager import OrderManager
from broker.position_tracker import PositionTracker
from signals.news_signal import NewsSignalChecker

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self):
        self.claude = ClaudeCaller()
        self.context = ContextBuilder()
        self.orders = OrderManager()
        self.tracker = PositionTracker()
        self.news_checker = NewsSignalChecker()
        self.ws_manager = None
        self.recent_signals: dict[str, list[tuple[float, dict]]] = defaultdict(list)
        self.CONFLUENCE_WINDOW = 300  # 5 minutes
        # Store bars reference from streamer
        self.streamer_bars: dict[str, list[dict]] = {}

    def should_call_claude(self, symbol: str, new_signals: list[dict]) -> bool:
        now = time.time()
        for sig in new_signals:
            self.recent_signals[symbol].append((now, sig))

        self.recent_signals[symbol] = [
            (ts, s) for ts, s in self.recent_signals[symbol]
            if now - ts < self.CONFLUENCE_WINDOW
        ]

        active_signals = [s for _, s in self.recent_signals[symbol]]

        # Any high severity -> call
        if any(s["severity"] == "high" for s in new_signals):
            return True

        # We hold a position in this symbol -> call on medium+
        held_symbols = {p["symbol"] for p in self.tracker.get_all_positions()}
        if symbol in held_symbols and any(s["severity"] in ("medium", "high") for s in new_signals):
            return True

        # Two or more medium signals in confluence window -> call
        medium_count = sum(1 for s in active_signals if s["severity"] == "medium")
        if medium_count >= 2:
            return True

        return False

    async def on_signal(self, symbol, signals, bar, indicators):
        for sig in signals:
            log_signal(symbol, sig["type"], sig["severity"], sig.get("detail", ""))

        if not self.should_call_claude(symbol, signals):
            return

        logger.info(f"Calling Claude for {symbol}: {[s['type'] for s in signals]}")

        bars_history = self.streamer_bars.get(symbol, [])
        ctx = self.context.build_opportunity_context(
            symbol, signals, bar, indicators, bars_history
        )
        prompt = opportunity_prompt(ctx)
        response = self.claude.call(prompt, "opportunity", symbol)
        decision = parse_opportunity_decision(response)

        if decision:
            logger.info(f"Claude decision for {symbol}: {decision['action']} (confidence: {decision['confidence']})")

            if self.ws_manager:
                await self.ws_manager.broadcast("decision", decision)

            if decision["action"] in ("buy", "sell"):
                result = self.orders.submit_order(
                    symbol=decision["symbol"],
                    side=decision["action"],
                    qty=decision["qty"],
                    order_type=decision["order_type"],
                    limit_price=decision.get("limit_price"),
                    ai_decision_id=decision.get("_decision_id"),
                    reason=decision["reasoning"],
                )
                logger.info(f"Order result for {symbol}: {result['status']}")
                if self.ws_manager:
                    await self.ws_manager.broadcast("trade", result)

        self.recent_signals[symbol] = []


def start_api_server():
    uvicorn.run(app, host=API_HOST, port=API_PORT, log_level="info")


async def main():
    # 1. Init database
    logger.info("Initializing database...")
    init_db()

    # 2. Seed watchlist if empty
    watchlist = get_watchlist()
    if not watchlist:
        logger.info("Seeding default watchlist...")
        for sym in DEFAULT_WATCHLIST:
            add_to_watchlist(sym, "system")
    watchlist = get_watchlist()
    symbols = [w["symbol"] for w in watchlist]
    logger.info(f"Watching {len(symbols)} symbols: {symbols}")

    # 3. Start API server in background thread
    logger.info(f"Starting API server on {API_HOST}:{API_PORT}...")
    server_thread = threading.Thread(target=start_api_server, daemon=True)
    server_thread.start()

    # 4. Set up orchestrator
    orchestrator = Orchestrator()
    orchestrator.ws_manager = ws_manager

    # 5. Set up data streamer
    async def on_bar(symbol, bar_data, indicators):
        await ws_manager.broadcast("bar", {
            "symbol": symbol, "bar": bar_data, "indicators": indicators,
        })

    async def on_signal(symbol, signals, bar, indicators):
        await orchestrator.on_signal(symbol, signals, bar, indicators)

    streamer = DataStreamer(symbols, on_bar_callback=on_bar, on_signal_callback=on_signal)
    orchestrator.streamer_bars = streamer.bars

    # 6. Periodic tasks
    async def position_review_loop():
        while True:
            await asyncio.sleep(900)  # 15 minutes
            try:
                positions = orchestrator.tracker.get_all_positions()
                for pos in positions:
                    pnl_pct = pos["unrealized_plpc"] * 100
                    if pnl_pct >= 5.0 or pnl_pct <= -3.0:
                        ctx = orchestrator.context.build_position_review_context(pos["symbol"], {})
                        prompt = position_review_prompt(ctx)
                        response = orchestrator.claude.call(prompt, "position_review", pos["symbol"])
                        decision = parse_position_decision(response)
                        if decision and decision.get("action") in ("close", "reduce"):
                            side = "sell" if pos["qty"] > 0 else "buy"
                            qty = pos["qty"] if decision["action"] == "close" else decision.get("qty", 0)
                            if qty > 0:
                                orchestrator.orders.submit_order(
                                    symbol=pos["symbol"], side=side, qty=abs(qty),
                                    reason=decision.get("reasoning", ""),
                                )
            except Exception as e:
                logger.error(f"Position review error: {e}")

    async def news_check_loop():
        while True:
            await asyncio.sleep(300)  # 5 minutes
            try:
                for sym in symbols[:15]:  # Cap to stay within rate limits
                    news_signals = orchestrator.news_checker.check_symbol(sym)
                    if news_signals:
                        await orchestrator.on_signal(sym, news_signals, {}, {})
            except Exception as e:
                logger.error(f"News check error: {e}")

    asyncio.create_task(position_review_loop())
    asyncio.create_task(news_check_loop())

    # 7. Start streaming (runs in executor since it blocks)
    logger.info("Starting data stream...")
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, streamer.start)


if __name__ == "__main__":
    asyncio.run(main())
