import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD, SMAIndicator
from ta.volatility import BollingerBands, AverageTrueRange


class IndicatorEngine:
    """Computes technical indicators from a list of bar dicts."""

    def compute(self, symbol: str, bars: list[dict]) -> dict:
        if len(bars) < 30:
            return {}

        df = pd.DataFrame(bars)
        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"].astype(float)
        result = {}

        # RSI (14)
        rsi = RSIIndicator(close, window=14)
        val = rsi.rsi().iloc[-1]
        result["rsi_14"] = round(float(val), 2) if pd.notna(val) else None

        # MACD (12, 26, 9)
        macd = MACD(close, window_slow=26, window_fast=12, window_sign=9)
        m = macd.macd().iloc[-1]
        s = macd.macd_signal().iloc[-1]
        h = macd.macd_diff().iloc[-1]
        result["macd"] = round(float(m), 4) if pd.notna(m) else None
        result["macd_signal"] = round(float(s), 4) if pd.notna(s) else None
        result["macd_hist"] = round(float(h), 4) if pd.notna(h) else None

        # Bollinger Bands (20, 2)
        bb = BollingerBands(close, window=20, window_dev=2)
        result["bb_upper"] = round(float(bb.bollinger_hband().iloc[-1]), 2) if pd.notna(bb.bollinger_hband().iloc[-1]) else None
        result["bb_mid"] = round(float(bb.bollinger_mavg().iloc[-1]), 2) if pd.notna(bb.bollinger_mavg().iloc[-1]) else None
        result["bb_lower"] = round(float(bb.bollinger_lband().iloc[-1]), 2) if pd.notna(bb.bollinger_lband().iloc[-1]) else None

        # SMA 20 and SMA 50
        sma20 = SMAIndicator(close, window=20).sma_indicator().iloc[-1]
        result["sma_20"] = round(float(sma20), 2) if pd.notna(sma20) else None
        if len(bars) >= 50:
            sma50 = SMAIndicator(close, window=50).sma_indicator().iloc[-1]
            result["sma_50"] = round(float(sma50), 2) if pd.notna(sma50) else None

        # ATR (14)
        atr = AverageTrueRange(high, low, close, window=14)
        atr_val = atr.average_true_range().iloc[-1]
        result["atr_14"] = round(float(atr_val), 4) if pd.notna(atr_val) else None

        # Volume SMA (20)
        vol_sma = SMAIndicator(volume, window=20).sma_indicator().iloc[-1]
        result["vol_sma_20"] = round(float(vol_sma), 0) if pd.notna(vol_sma) else None

        # Volume ratio
        current_vol = bars[-1]["volume"]
        avg_vol = result.get("vol_sma_20")
        if avg_vol and avg_vol > 0:
            result["volume_ratio"] = round(current_vol / avg_vol, 2)
        else:
            result["volume_ratio"] = None

        return result
