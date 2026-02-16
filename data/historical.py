from datetime import datetime, timedelta
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from broker.alpaca_client import get_historical_client
import yfinance as yf


class HistoricalData:
    def __init__(self):
        self.client = get_historical_client()

    def get_bars_alpaca(self, symbol: str, days: int = 30, timeframe: str = "1Min") -> list[dict]:
        tf = TimeFrame.Minute if timeframe == "1Min" else TimeFrame.Day
        request = StockBarsRequest(
            symbol_or_symbols=symbol,
            start=datetime.now() - timedelta(days=days),
            end=datetime.now(),
            timeframe=tf,
        )
        bars = self.client.get_stock_bars(request)
        return [
            {
                "timestamp": b.timestamp.isoformat(),
                "open": float(b.open),
                "high": float(b.high),
                "low": float(b.low),
                "close": float(b.close),
                "volume": int(b.volume),
            }
            for b in bars[symbol]
        ]

    def get_daily_bars_yfinance(self, symbol: str, period: str = "1y") -> list[dict]:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period)
        return [
            {
                "timestamp": idx.isoformat(),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "close": round(float(row["Close"]), 2),
                "volume": int(row["Volume"]),
            }
            for idx, row in df.iterrows()
        ]
