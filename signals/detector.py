from signals.volume import check_volume_signals
from signals.price import check_price_signals
from signals.momentum import check_momentum_signals


class SignalDetector:
    def check(
        self,
        symbol: str,
        bar: dict,
        indicators: dict,
        bars_history: list[dict],
    ) -> list[dict]:
        signals = []
        signals.extend(check_volume_signals(symbol, bar, indicators))
        signals.extend(check_price_signals(symbol, bar, indicators, bars_history))
        signals.extend(check_momentum_signals(symbol, bar, indicators))
        return signals
