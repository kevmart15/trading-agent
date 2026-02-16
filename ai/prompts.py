import json

SYSTEM_PREAMBLE = """You are a stock trading analyst AI. You analyze market data and make trading decisions.

RULES:
1. You MUST respond with valid JSON matching the schema provided.
2. You are advising for a paper trading account. Be willing to trade but not reckless.
3. Every decision must include clear reasoning.
4. You cannot override safety limits. The system enforces position sizes and daily loss limits independently.
5. Consider the full context: current positions, account equity, recent trades, and news.
6. Prefer high-probability setups. When uncertain, recommend "hold" or "watch".
7. Always specify exact quantities and prices when recommending trades.
"""


def opportunity_prompt(context: dict) -> str:
    acct = context["account"]
    return f"""{SYSTEM_PREAMBLE}

## SITUATION
Symbol: {context["symbol"]}
Current Price: ${context["current_price"]}
Signals Detected: {json.dumps(context["signals"], indent=2)}

## TECHNICAL INDICATORS
{json.dumps(context["indicators"], indent=2)}

## RECENT PRICE ACTION (last 10 bars, newest last)
{json.dumps(context["recent_bars"][-10:], indent=2)}

## ACCOUNT STATE
Equity: ${acct["equity"]:,.2f}
Cash: ${acct["cash"]:,.2f}
Daily P&L: ${acct["daily_pnl"]:,.2f} ({acct["daily_pnl_pct"]:.2f}%)

## CURRENT POSITIONS
{json.dumps(context["open_positions"], indent=2)}

## RECENT NEWS
{json.dumps(context["recent_news"][:5], indent=2)}

## RECENT AI DECISIONS ON THIS SYMBOL
{json.dumps(context["recent_decisions"], indent=2)}

## YOUR TASK
Analyze this opportunity and decide whether to trade.

Respond with EXACTLY this JSON structure (no other text):
```json
{{
  "action": "buy" | "sell" | "hold" | "watch",
  "symbol": "{context["symbol"]}",
  "qty": 0,
  "order_type": "market" | "limit",
  "limit_price": null,
  "stop_loss": null,
  "take_profit": null,
  "confidence": 0.0,
  "reasoning": "",
  "risk_factors": [],
  "time_horizon": "scalp" | "intraday" | "swing"
}}
```"""


def position_review_prompt(context: dict) -> str:
    pos = context["position"]
    acct = context["account"]
    return f"""{SYSTEM_PREAMBLE}

## POSITION UNDER REVIEW
Symbol: {pos["symbol"]}
Shares: {pos["qty"]}
Entry: ${pos["avg_entry"]}
Current: ${pos["current_price"]}
Unrealized P&L: ${pos["unrealized_pl"]:,.2f} ({pos["unrealized_plpc"]:.2%})

## TECHNICAL INDICATORS
{json.dumps(context["indicators"], indent=2)}

## ACCOUNT STATE
Equity: ${acct["equity"]:,.2f}
Daily P&L: ${acct["daily_pnl"]:,.2f}

## ALL OPEN POSITIONS
{json.dumps(context["all_positions"], indent=2)}

## RECENT NEWS
{json.dumps(context["recent_news"][:5], indent=2)}

## PREVIOUS DECISIONS ON THIS SYMBOL
{json.dumps(context["recent_decisions"], indent=2)}

## YOUR TASK
Should we hold, add to, reduce, or close this position?

Respond with EXACTLY this JSON structure (no other text):
```json
{{
  "action": "hold" | "add" | "reduce" | "close",
  "symbol": "{pos["symbol"]}",
  "qty": 0,
  "order_type": "market" | "limit",
  "limit_price": null,
  "new_stop_loss": null,
  "new_take_profit": null,
  "confidence": 0.0,
  "reasoning": "",
  "urgency": "low" | "medium" | "high"
}}
```"""


def morning_briefing_prompt(context: dict) -> str:
    return f"""{SYSTEM_PREAMBLE}

## ACCOUNT OVERVIEW
{json.dumps(context["account"], indent=2)}

## OPEN POSITIONS
{json.dumps(context["open_positions"], indent=2)}

## RECENT TRADES (last 20)
{json.dumps(context["recent_trades"], indent=2)}

## MARKET NEWS
{json.dumps(context["market_news"][:10], indent=2)}

## YOUR TASK
Provide the daily morning briefing. Analyze:
1. Overall portfolio health
2. Each open position -- hold/close recommendation
3. Market conditions based on news
4. What to watch today
5. Risk assessment for the day

Respond with EXACTLY this JSON structure (no other text):
```json
{{
  "market_outlook": "bullish" | "bearish" | "neutral" | "cautious",
  "outlook_reasoning": "",
  "position_reviews": [
    {{"symbol": "", "action": "hold" | "close" | "reduce", "reasoning": ""}}
  ],
  "watchlist_add": [],
  "watchlist_remove": [],
  "watchlist_reasoning": "",
  "risk_level": "low" | "moderate" | "elevated" | "high",
  "risk_factors": [],
  "daily_strategy": ""
}}
```"""
