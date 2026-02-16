import logging

logger = logging.getLogger(__name__)

VALID_OPPORTUNITY_ACTIONS = {"buy", "sell", "hold", "watch"}
VALID_POSITION_ACTIONS = {"hold", "add", "reduce", "close"}


def parse_opportunity_decision(response: dict | None) -> dict | None:
    if response is None:
        return None
    if "raw_response" in response and response.get("action") == "none":
        logger.warning("Claude returned unparseable response")
        return None

    action = response.get("action", "").lower()
    if action not in VALID_OPPORTUNITY_ACTIONS:
        logger.warning(f"Invalid action '{action}' from Claude")
        return None

    qty = response.get("qty", 0)
    if action in ("buy", "sell") and (not isinstance(qty, (int, float)) or qty <= 0):
        logger.warning(f"Invalid qty '{qty}' for action '{action}'")
        return None

    return {
        "action": action,
        "symbol": response.get("symbol", ""),
        "qty": float(qty),
        "order_type": response.get("order_type", "market"),
        "limit_price": response.get("limit_price"),
        "stop_loss": response.get("stop_loss"),
        "take_profit": response.get("take_profit"),
        "confidence": float(response.get("confidence", 0)),
        "reasoning": response.get("reasoning", ""),
        "risk_factors": response.get("risk_factors", []),
        "time_horizon": response.get("time_horizon", "intraday"),
        "_decision_id": response.get("_decision_id"),
    }


def parse_position_decision(response: dict | None) -> dict | None:
    if response is None:
        return None
    action = response.get("action", "").lower()
    if action not in VALID_POSITION_ACTIONS:
        return None
    return response


def parse_morning_briefing(response: dict | None) -> dict | None:
    if response is None:
        return None
    if "market_outlook" not in response:
        return None
    return response
