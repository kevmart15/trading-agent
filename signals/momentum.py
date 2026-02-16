def check_momentum_signals(symbol: str, bar: dict, indicators: dict) -> list[dict]:
    signals = []

    # RSI extremes
    rsi = indicators.get("rsi_14")
    if rsi is not None:
        if rsi >= 75:
            signals.append({
                "type": "rsi_overbought",
                "symbol": symbol,
                "severity": "medium",
                "detail": f"RSI at {rsi} (overbought)",
            })
        elif rsi <= 25:
            signals.append({
                "type": "rsi_oversold",
                "symbol": symbol,
                "severity": "medium",
                "detail": f"RSI at {rsi} (oversold)",
            })

    # MACD histogram momentum shift
    macd = indicators.get("macd")
    macd_sig = indicators.get("macd_signal")
    if macd is not None and macd_sig is not None:
        if abs(macd - macd_sig) < 0.05 and macd > macd_sig:
            signals.append({
                "type": "macd_cross_bullish",
                "symbol": symbol,
                "severity": "medium",
                "detail": "MACD crossing signal line bullish",
            })
        elif abs(macd - macd_sig) < 0.05 and macd < macd_sig:
            signals.append({
                "type": "macd_cross_bearish",
                "symbol": symbol,
                "severity": "medium",
                "detail": "MACD crossing signal line bearish",
            })

    return signals
