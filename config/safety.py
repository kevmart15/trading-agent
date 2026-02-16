"""
HARDCODED SAFETY LIMITS
-----------------------
These values are intentionally NOT configurable via .env or any external input.
Changing them requires editing this file, committing the change, and restarting.
The AI agent has no mechanism to read or modify these values.
"""

# Maximum dollar loss allowed per day before all trading halts
MAX_DAILY_LOSS_DOLLARS: float = 500.00

# Maximum percentage loss of portfolio per day
MAX_DAILY_LOSS_PERCENT: float = 2.0

# Maximum dollar value of any single position
MAX_POSITION_SIZE_DOLLARS: float = 5000.00

# Maximum percentage of portfolio in any single position
MAX_POSITION_SIZE_PERCENT: float = 10.0

# Maximum number of trades (round trips) per day
MAX_TRADES_PER_DAY: int = 20

# Maximum number of open positions at any time
MAX_OPEN_POSITIONS: int = 10

# Maximum number of AI calls per day (cost control)
MAX_AI_CALLS_PER_DAY: int = 50

# If equity drops below this, halt all trading until manual reset
CIRCUIT_BREAKER_EQUITY_FLOOR: float = 20000.00

# Minimum time between trades on the same symbol (seconds)
MIN_TRADE_INTERVAL_SECONDS: int = 60

# Order types allowed
ALLOWED_ORDER_TYPES: list[str] = ["market", "limit"]
ALLOWED_TIME_IN_FORCE: list[str] = ["day", "gtc"]
