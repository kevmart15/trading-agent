def check_price_signals(
    symbol: str, bar: dict, indicators: dict, bars_history: list[dict]
) -> list[dict]:
    signals = []
    close = bar["close"]

    # Bollinger Band breakout
    bb_upper = indicators.get("bb_upper")
    bb_lower = indicators.get("bb_lower")
    if bb_upper and close > bb_upper:
        signals.append({
            "type": "bb_upper_break",
            "symbol": symbol,
            "severity": "medium",
            "detail": f"Price {close} broke above upper BB {bb_upper}",
        })
    if bb_lower and close < bb_lower:
        signals.append({
            "type": "bb_lower_break",
            "symbol": symbol,
            "severity": "medium",
            "detail": f"Price {close} broke below lower BB {bb_lower}",
        })

    # 20-bar high/low breakout
    if len(bars_history) >= 20:
        recent = bars_history[-20:]
        high_20 = max(b["high"] for b in recent[:-1])
        low_20 = min(b["low"] for b in recent[:-1])
        if close > high_20:
            signals.append({
                "type": "high_breakout_20",
                "symbol": symbol,
                "severity": "high",
                "detail": f"New 20-bar high: {close} > {high_20}",
            })
        if close < low_20:
            signals.append({
                "type": "low_breakdown_20",
                "symbol": symbol,
                "severity": "high",
                "detail": f"New 20-bar low: {close} < {low_20}",
            })

    # SMA crossover
    sma_20 = indicators.get("sma_20")
    if sma_20 and len(bars_history) >= 2:
        prev_close = bars_history[-2]["close"]
        if prev_close < sma_20 and close > sma_20:
            signals.append({
                "type": "sma20_cross_above",
                "symbol": symbol,
                "severity": "low",
                "detail": f"Price crossed above SMA20 ({sma_20})",
            })
        elif prev_close > sma_20 and close < sma_20:
            signals.append({
                "type": "sma20_cross_below",
                "symbol": symbol,
                "severity": "low",
                "detail": f"Price crossed below SMA20 ({sma_20})",
            })

    return signals
