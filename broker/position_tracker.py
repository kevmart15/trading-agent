from broker.alpaca_client import get_trading_client


class PositionTracker:
    def __init__(self):
        self.client = get_trading_client()

    def get_all_positions(self) -> list[dict]:
        positions = self.client.get_all_positions()
        return [
            {
                "symbol": p.symbol,
                "qty": float(p.qty),
                "side": p.side,
                "avg_entry": float(p.avg_entry_price),
                "current_price": float(p.current_price),
                "market_value": float(p.market_value),
                "unrealized_pl": float(p.unrealized_pl),
                "unrealized_plpc": float(p.unrealized_plpc),
            }
            for p in positions
        ]

    def get_account_summary(self) -> dict:
        acct = self.client.get_account()
        last_equity = float(acct.last_equity)
        equity = float(acct.equity)
        daily_pnl = equity - last_equity
        return {
            "equity": equity,
            "cash": float(acct.cash),
            "buying_power": float(acct.buying_power),
            "portfolio_value": float(acct.portfolio_value),
            "daily_pnl": daily_pnl,
            "daily_pnl_pct": (daily_pnl / last_equity * 100) if last_equity > 0 else 0.0,
        }
