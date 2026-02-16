from alpaca.trading.client import TradingClient
from alpaca.data.live import StockDataStream
from alpaca.data.historical import StockHistoricalDataClient
from config.settings import ALPACA_API_KEY, ALPACA_SECRET_KEY


def get_trading_client() -> TradingClient:
    return TradingClient(ALPACA_API_KEY, ALPACA_SECRET_KEY, paper=True)


def get_data_stream() -> StockDataStream:
    return StockDataStream(ALPACA_API_KEY, ALPACA_SECRET_KEY)


def get_historical_client() -> StockHistoricalDataClient:
    return StockHistoricalDataClient(ALPACA_API_KEY, ALPACA_SECRET_KEY)
