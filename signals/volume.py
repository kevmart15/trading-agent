def check_volume_signals(symbol: str, bar: dict, indicators: dict) -> list[dict]:
    signals = []
    vol_ratio = indicators.get("volume_ratio")
    if vol_ratio is not None and vol_ratio >= 3.0:
        signals.append({
            "type": "volume_spike",
            "symbol": symbol,
            "severity": "high" if vol_ratio >= 5.0 else "medium",
            "detail": f"Volume {vol_ratio:.1f}x average",
            "volume_ratio": vol_ratio,
        })
    return signals
