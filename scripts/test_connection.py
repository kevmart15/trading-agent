"""
Verify Alpaca and Finnhub API connectivity.
Run: python -m scripts.test_connection
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import ALPACA_API_KEY, ALPACA_SECRET_KEY, FINNHUB_API_KEY
from db.database import init_db


def test_alpaca():
    print("--- Alpaca ---")
    if not ALPACA_API_KEY or ALPACA_API_KEY.startswith("PKXX"):
        print("SKIP: No real API key configured (update .env)")
        return False

    from alpaca.trading.client import TradingClient

    client = TradingClient(ALPACA_API_KEY, ALPACA_SECRET_KEY, paper=True)
    acct = client.get_account()
    print(f"  Account status: {acct.status}")
    print(f"  Equity: ${float(acct.equity):,.2f}")
    print(f"  Cash: ${float(acct.cash):,.2f}")
    print(f"  Buying power: ${float(acct.buying_power):,.2f}")
    print("  OK")
    return True


def test_finnhub():
    print("--- Finnhub ---")
    if not FINNHUB_API_KEY or FINNHUB_API_KEY.startswith("XXXX"):
        print("SKIP: No real API key configured (update .env)")
        return False

    import finnhub

    client = finnhub.Client(api_key=FINNHUB_API_KEY)
    quote = client.quote("AAPL")
    print(f"  AAPL current: ${quote.get('c', 0):.2f}")
    print(f"  AAPL change: {quote.get('dp', 0):.2f}%")
    print("  OK")
    return True


def test_database():
    print("--- Database ---")
    init_db()
    from db.queries import get_watchlist, add_to_watchlist

    add_to_watchlist("TEST", "system")
    wl = get_watchlist()
    found = any(w["symbol"] == "TEST" for w in wl)
    from db.queries import remove_from_watchlist

    remove_from_watchlist("TEST")
    print(f"  Write/Read/Delete: {'OK' if found else 'FAIL'}")
    return found


if __name__ == "__main__":
    print("=== Connection Test ===\n")
    db_ok = test_database()
    print()
    alpaca_ok = test_alpaca()
    print()
    finnhub_ok = test_finnhub()
    print()
    print("=== Summary ===")
    print(f"  Database: {'OK' if db_ok else 'FAIL'}")
    print(f"  Alpaca:   {'OK' if alpaca_ok else 'SKIPPED (no key)'}")
    print(f"  Finnhub:  {'OK' if finnhub_ok else 'SKIPPED (no key)'}")
