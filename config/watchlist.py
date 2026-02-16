"""
Default watchlist. Can be updated via dashboard settings page,
which writes changes to the database. This file provides defaults
on first boot only.
"""

DEFAULT_WATCHLIST: list[str] = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA",
    "META", "TSLA", "SPY", "QQQ", "AMD",
    "NFLX", "CRM", "ORCL", "AVGO", "COST",
]

SECTOR_MAP: dict[str, str] = {
    "AAPL": "Technology", "MSFT": "Technology", "GOOGL": "Technology",
    "AMZN": "Consumer Cyclical", "NVDA": "Technology", "META": "Technology",
    "TSLA": "Consumer Cyclical", "SPY": "ETF", "QQQ": "ETF",
    "AMD": "Technology", "NFLX": "Communication", "CRM": "Technology",
    "ORCL": "Technology", "AVGO": "Technology", "COST": "Consumer Defensive",
}
