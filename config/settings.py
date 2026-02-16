import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Alpaca
ALPACA_API_KEY: str = os.getenv("ALPACA_API_KEY", "")
ALPACA_SECRET_KEY: str = os.getenv("ALPACA_SECRET_KEY", "")
ALPACA_PAPER: bool = True  # ALWAYS paper trading

# Finnhub
FINNHUB_API_KEY: str = os.getenv("FINNHUB_API_KEY", "")

# Server
API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
API_PORT: int = int(os.getenv("API_PORT", "8000"))

# Claude
CLAUDE_PATH: str = os.getenv("CLAUDE_PATH", "claude")
CLAUDE_MODEL: str = os.getenv("CLAUDE_MODEL", "")
CLAUDE_TIMEOUT: int = int(os.getenv("CLAUDE_TIMEOUT", "120"))

# Database
DB_PATH: Path = Path(__file__).resolve().parent.parent / "data_store" / "trading.db"

# Bar aggregation
BAR_TIMEFRAME: str = "1Min"
