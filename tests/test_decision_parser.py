"""Tests for AI decision parser."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ai.decision_parser import parse_opportunity_decision, parse_position_decision, parse_morning_briefing


def test_parses_valid_buy():
    response = {
        "action": "buy",
        "symbol": "AAPL",
        "qty": 10,
        "order_type": "market",
        "confidence": 0.8,
        "reasoning": "Strong momentum",
    }
    result = parse_opportunity_decision(response)
    assert result is not None
    assert result["action"] == "buy"
    assert result["qty"] == 10.0
    assert result["confidence"] == 0.8


def test_parses_hold():
    response = {"action": "hold", "symbol": "AAPL", "qty": 0, "confidence": 0.5, "reasoning": "Wait"}
    result = parse_opportunity_decision(response)
    assert result is not None
    assert result["action"] == "hold"


def test_rejects_invalid_action():
    response = {"action": "yolo", "symbol": "AAPL", "qty": 10}
    result = parse_opportunity_decision(response)
    assert result is None


def test_rejects_buy_with_zero_qty():
    response = {"action": "buy", "symbol": "AAPL", "qty": 0}
    result = parse_opportunity_decision(response)
    assert result is None


def test_rejects_buy_with_negative_qty():
    response = {"action": "buy", "symbol": "AAPL", "qty": -5}
    result = parse_opportunity_decision(response)
    assert result is None


def test_handles_none_input():
    assert parse_opportunity_decision(None) is None


def test_handles_raw_response():
    response = {"raw_response": "I don't know", "action": "none"}
    result = parse_opportunity_decision(response)
    assert result is None


def test_position_review_valid():
    response = {"action": "close", "symbol": "AAPL", "qty": 10, "reasoning": "Take profit"}
    result = parse_position_decision(response)
    assert result is not None
    assert result["action"] == "close"


def test_position_review_invalid():
    response = {"action": "invalid"}
    assert parse_position_decision(response) is None


def test_morning_briefing_valid():
    response = {"market_outlook": "bullish", "position_reviews": [], "risk_level": "low"}
    result = parse_morning_briefing(response)
    assert result is not None


def test_morning_briefing_invalid():
    response = {"some_field": "value"}
    assert parse_morning_briefing(response) is None
