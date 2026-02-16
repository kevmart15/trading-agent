from broker.position_tracker import PositionTracker
from data.news import NewsFetcher
from db.queries import get_recent_decisions, get_recent_trades


class ContextBuilder:
    def __init__(self):
        self.tracker = PositionTracker()
        self.news = NewsFetcher()

    def build_opportunity_context(
        self,
        symbol: str,
        signals: list[dict],
        current_bar: dict,
        indicators: dict,
        bars_history: list[dict],
    ) -> dict:
        return {
            "symbol": symbol,
            "signals": signals,
            "current_price": current_bar.get("close", 0),
            "current_bar": current_bar,
            "indicators": indicators,
            "recent_bars": bars_history[-20:],
            "account": self.tracker.get_account_summary(),
            "open_positions": self.tracker.get_all_positions(),
            "recent_news": self._safe_news(symbol),
            "recent_decisions": get_recent_decisions(symbol, limit=5),
            "recent_trades": get_recent_trades(symbol, limit=5),
        }

    def build_position_review_context(self, symbol: str, indicators: dict) -> dict:
        positions = self.tracker.get_all_positions()
        position = next((p for p in positions if p["symbol"] == symbol), None)
        return {
            "symbol": symbol,
            "position": position,
            "indicators": indicators,
            "account": self.tracker.get_account_summary(),
            "all_positions": positions,
            "recent_news": self._safe_news(symbol),
            "recent_decisions": get_recent_decisions(symbol, limit=5),
        }

    def build_morning_briefing_context(self) -> dict:
        return {
            "account": self.tracker.get_account_summary(),
            "open_positions": self.tracker.get_all_positions(),
            "market_news": self._safe_market_news(),
            "recent_trades": get_recent_trades(limit=20),
            "recent_decisions": get_recent_decisions(limit=10),
        }

    def _safe_news(self, symbol: str) -> list[dict]:
        try:
            return self.news.get_company_news(symbol)
        except Exception:
            return []

    def _safe_market_news(self) -> list[dict]:
        try:
            return self.news.get_market_news()
        except Exception:
            return []
