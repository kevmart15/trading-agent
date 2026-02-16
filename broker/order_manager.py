from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
from broker.alpaca_client import get_trading_client
from safety.guard import SafetyGuard
from db.queries import log_trade


class OrderManager:
    def __init__(self):
        self.client = get_trading_client()
        self.guard = SafetyGuard(self.client)

    def submit_order(
        self,
        symbol: str,
        side: str,
        qty: float,
        order_type: str = "market",
        limit_price: float | None = None,
        ai_decision_id: int | None = None,
        reason: str = "",
    ) -> dict:
        check = self.guard.pre_trade_check(symbol, side, qty, order_type, limit_price)
        if not check["allowed"]:
            log_trade(symbol, side, qty, "REJECTED", check["reason"], ai_decision_id)
            return {"status": "rejected", "reason": check["reason"]}

        order_side = OrderSide.BUY if side == "buy" else OrderSide.SELL

        if order_type == "market":
            req = MarketOrderRequest(
                symbol=symbol, qty=qty, side=order_side, time_in_force=TimeInForce.DAY,
            )
        elif order_type == "limit":
            req = LimitOrderRequest(
                symbol=symbol, qty=qty, side=order_side,
                time_in_force=TimeInForce.DAY, limit_price=limit_price,
            )
        else:
            return {"status": "rejected", "reason": f"Disallowed order type: {order_type}"}

        order = self.client.submit_order(order_data=req)
        log_trade(symbol, side, qty, "SUBMITTED", reason, ai_decision_id, str(order.id))
        return {"status": "submitted", "order_id": str(order.id)}
