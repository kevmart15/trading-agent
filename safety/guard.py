import time
import logging
from config.safety import (
    MAX_DAILY_LOSS_DOLLARS, MAX_DAILY_LOSS_PERCENT,
    MAX_POSITION_SIZE_DOLLARS, MAX_POSITION_SIZE_PERCENT,
    MAX_TRADES_PER_DAY, MAX_OPEN_POSITIONS,
    CIRCUIT_BREAKER_EQUITY_FLOOR, MIN_TRADE_INTERVAL_SECONDS,
    ALLOWED_ORDER_TYPES,
)
from db.queries import get_trade_count_today, get_last_trade_time

logger = logging.getLogger(__name__)


class SafetyGuard:
    def __init__(self, trading_client):
        self.client = trading_client

    def pre_trade_check(
        self,
        symbol: str,
        side: str,
        qty: float,
        order_type: str,
        limit_price: float | None,
    ) -> dict:
        # 1. Order type
        if order_type not in ALLOWED_ORDER_TYPES:
            return {"allowed": False, "reason": f"Order type '{order_type}' not allowed"}

        # 2. Circuit breaker
        acct = self.client.get_account()
        equity = float(acct.equity)
        if equity < CIRCUIT_BREAKER_EQUITY_FLOOR:
            return {"allowed": False, "reason": f"Equity ${equity:.2f} below circuit breaker ${CIRCUIT_BREAKER_EQUITY_FLOOR:.2f}"}

        # 3. Daily loss
        last_equity = float(acct.last_equity)
        daily_pnl = equity - last_equity
        if daily_pnl <= -MAX_DAILY_LOSS_DOLLARS:
            return {"allowed": False, "reason": f"Daily loss ${abs(daily_pnl):.2f} exceeds max ${MAX_DAILY_LOSS_DOLLARS:.2f}"}
        if last_equity > 0:
            daily_pnl_pct = (daily_pnl / last_equity) * 100
            if daily_pnl_pct <= -MAX_DAILY_LOSS_PERCENT:
                return {"allowed": False, "reason": f"Daily loss {abs(daily_pnl_pct):.1f}% exceeds max {MAX_DAILY_LOSS_PERCENT}%"}

        # 4. Trade count
        trades_today = get_trade_count_today()
        if trades_today >= MAX_TRADES_PER_DAY:
            return {"allowed": False, "reason": f"Trade count {trades_today} reached daily max {MAX_TRADES_PER_DAY}"}

        # 5. Open positions limit (buys only)
        if side == "buy":
            positions = self.client.get_all_positions()
            existing_symbols = {p.symbol for p in positions}
            if symbol not in existing_symbols and len(positions) >= MAX_OPEN_POSITIONS:
                return {"allowed": False, "reason": f"Open positions ({len(positions)}) at max ({MAX_OPEN_POSITIONS})"}

        # 6. Position size (buys only)
        if side == "buy":
            price = limit_price if limit_price else self._get_latest_price(symbol)
            if price > 0:
                estimated_cost = qty * price
                if estimated_cost > MAX_POSITION_SIZE_DOLLARS:
                    return {"allowed": False, "reason": f"Position size ${estimated_cost:.2f} exceeds max ${MAX_POSITION_SIZE_DOLLARS:.2f}"}
                if equity > 0:
                    portfolio_pct = (estimated_cost / equity) * 100
                    if portfolio_pct > MAX_POSITION_SIZE_PERCENT:
                        return {"allowed": False, "reason": f"Position {portfolio_pct:.1f}% of portfolio exceeds max {MAX_POSITION_SIZE_PERCENT}%"}

        # 7. Trade interval
        last_time = get_last_trade_time(symbol)
        if last_time is not None:
            elapsed = time.time() - last_time
            if elapsed < MIN_TRADE_INTERVAL_SECONDS:
                return {"allowed": False, "reason": f"Only {elapsed:.0f}s since last {symbol} trade (min {MIN_TRADE_INTERVAL_SECONDS}s)"}

        return {"allowed": True}

    def _get_latest_price(self, symbol: str) -> float:
        try:
            from alpaca.data.historical import StockHistoricalDataClient
            from alpaca.data.requests import StockLatestQuoteRequest
            from config.settings import ALPACA_API_KEY, ALPACA_SECRET_KEY
            client = StockHistoricalDataClient(ALPACA_API_KEY, ALPACA_SECRET_KEY)
            quote = client.get_stock_latest_quote(StockLatestQuoteRequest(symbol_or_symbols=symbol))
            return float(quote[symbol].ask_price)
        except Exception:
            return 0.0
