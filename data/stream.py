from collections import defaultdict
from alpaca.data.live import StockDataStream
from config.settings import ALPACA_API_KEY, ALPACA_SECRET_KEY
from data.indicators import IndicatorEngine
from signals.detector import SignalDetector


class DataStreamer:
    def __init__(self, symbols: list[str], on_bar_callback=None, on_signal_callback=None):
        self.symbols = symbols
        self.stream = StockDataStream(ALPACA_API_KEY, ALPACA_SECRET_KEY)
        self.indicator_engine = IndicatorEngine()
        self.signal_detector = SignalDetector()
        self.on_bar = on_bar_callback
        self.on_signal = on_signal_callback
        self.bars: dict[str, list[dict]] = defaultdict(list)

    async def _handle_bar(self, bar) -> None:
        symbol = bar.symbol
        bar_data = {
            "timestamp": bar.timestamp.isoformat(),
            "open": float(bar.open),
            "high": float(bar.high),
            "low": float(bar.low),
            "close": float(bar.close),
            "volume": int(bar.volume),
            "vwap": float(bar.vwap) if hasattr(bar, "vwap") and bar.vwap else None,
        }
        self.bars[symbol].append(bar_data)

        # Keep rolling window of 200 bars
        if len(self.bars[symbol]) > 200:
            self.bars[symbol] = self.bars[symbol][-200:]

        # Compute indicators
        indicators = self.indicator_engine.compute(symbol, self.bars[symbol])

        # Check for signals
        signals = self.signal_detector.check(symbol, bar_data, indicators, self.bars[symbol])

        # Broadcast bar + indicators to dashboard
        if self.on_bar:
            await self.on_bar(symbol, bar_data, indicators)

        # If signals fired, notify orchestrator
        if signals and self.on_signal:
            await self.on_signal(symbol, signals, bar_data, indicators)

    def start(self) -> None:
        self.stream.subscribe_bars(self._handle_bar, *self.symbols)
        self.stream.run()
