from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from src.core.message_bus import MessageBus, Event
from src.core.metrics import metrics

logger = logging.getLogger(__name__)

_bus: MessageBus | None = None


# ==========
# Core math helpers
# ==========

def _rolling_mean(values: List[float], period: int) -> List[float]:
    if period <= 0:
        return values[:]
    out: List[float] = []
    window_sum = 0.0
    for i, v in enumerate(values):
        window_sum += v
        if i >= period:
            window_sum -= values[i - period]
        if i + 1 >= period:
            out.append(window_sum / period)
        else:
            out.append(window_sum / (i + 1))
    return out


# ==========
# EMA / RSI / MACD
# ==========

def ema(values: List[float], period: int) -> List[float]:
    if not values:
        return []
    k = 2 / (period + 1)
    out: List[float] = []
    prev = values[0]
    out.append(prev)
    for v in values[1:]:
        prev = (v - prev) * k + prev
        out.append(prev)
    return out


def rsi(values: List[float], period: int = 14) -> List[float]:
    if len(values) < period + 1:
        # default neutral RSI
        return [50.0] * len(values)
    gains: List[float] = []
    losses: List[float] = []
    for i in range(1, len(values)):
        diff = values[i] - values[i - 1]
        gains.append(max(diff, 0.0))
        losses.append(max(-diff, 0.0))

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    rsis: List[float] = [50.0] * (period + 1)
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        if avg_loss == 0:
            rsi_val = 100.0
        else:
            rs = avg_gain / avg_loss
            rsi_val = 100 - (100 / (1 + rs))
        rsis.append(rsi_val)
    while len(rsis) < len(values):
        rsis.append(rsis[-1])
    return rsis


def macd(values: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, List[float]]:
    if not values:
        return {"macd": [], "signal": [], "hist": []}
    ema_fast = ema(values, fast)
    ema_slow = ema(values, slow)
    macd_line = [f - s for f, s in zip(ema_fast, ema_slow)]
    signal_line = ema(macd_line, signal)
    hist = [m - s for m, s in zip(macd_line, signal_line)]
    return {"macd": macd_line, "signal": signal_line, "hist": hist}


# ==========
# New indicators: SMA / CCI / Bollinger Bands / ATR
# ==========

def sma(values: List[float], period: int) -> List[float]:
    return _rolling_mean(values, period)


def cci(candles: List[Dict[str, Any]], period: int = 20) -> List[float]:
    if not candles:
        return []
    typical_prices: List[float] = [
        (float(c["high"]) + float(c["low"]) + float(c["close"])) / 3.0 for c in candles
    ]
    sma_tp = sma(typical_prices, period)
    out: List[float] = []
    for i in range(len(typical_prices)):
        if i + 1 < period:
            out.append(0.0)
            continue
        window = typical_prices[i + 1 - period : i + 1]
        mean_tp = sma_tp[i]
        mean_dev = sum(abs(x - mean_tp) for x in window) / period if period > 0 else 0.0
        if mean_dev == 0:
            out.append(0.0)
        else:
            out.append((typical_prices[i] - mean_tp) / (0.015 * mean_dev))
    return out


def bollinger_bands(values: List[float], period: int = 20, mult: float = 2.0) -> Dict[str, List[float]]:
    if not values:
        return {"mid": [], "upper": [], "lower": []}
    mid = sma(values, period)
    upper: List[float] = []
    lower: List[float] = []
    for i in range(len(values)):
        if i + 1 < period:
            upper.append(mid[i])
            lower.append(mid[i])
            continue
        window = values[i + 1 - period : i + 1]
        mean = mid[i]
        var = sum((x - mean) ** 2 for x in window) / period
        std = var ** 0.5
        upper.append(mean + mult * std)
        lower.append(mean - mult * std)
    return {"mid": mid, "upper": upper, "lower": lower}


def atr(candles: List[Dict[str, Any]], period: int = 14) -> List[float]:
    if not candles:
        return []
    trs: List[float] = []
    prev_close: float | None = None
    for c in candles:
        high = float(c["high"])
        low = float(c["low"])
        if prev_close is None:
            tr = high - low
        else:
            tr = max(
                high - low,
                abs(high - prev_close),
                abs(low - prev_close),
            )
        trs.append(tr)
        prev_close = float(c["close"])
    return ema(trs, period)


# ==========
# Event handlers
# ==========

async def on_market_ohlcv_ready(evt: Event) -> None:
    payload = evt.payload
    candles: List[Dict[str, Any]] = payload.get("candles", [])
    if not candles:
        return

    closes = [float(c["close"]) for c in candles]
    symbol = payload.get("symbol")
    interval = payload.get("interval")

    # Base indicators (previous)
    ema_fast = ema(closes, 12)
    ema_slow = ema(closes, 26)
    rsi_vals = rsi(closes, 14)
    macd_obj = macd(closes, 12, 26, 9)

    # New indicators
    sma20_vals = sma(closes, 20)
    cci20_vals = cci(candles, 20)
    bb = bollinger_bands(closes, 20, 2.0)
    atr14_vals = atr(candles, 14)

    series: List[Dict[str, Any]] = []
    for idx, c in enumerate(candles):
        item = dict(c)
        # old
        item["ema_fast"] = ema_fast[idx]
        item["ema_slow"] = ema_slow[idx]
        item["rsi"] = rsi_vals[idx]
        item["macd"] = macd_obj["macd"][idx]
        item["macd_signal"] = macd_obj["signal"][idx]
        item["macd_hist"] = macd_obj["hist"][idx]
        # new
        item["sma20"] = sma20_vals[idx]
        item["cci20"] = cci20_vals[idx]
        item["bb_mid"] = bb["mid"][idx]
        item["bb_upper"] = bb["upper"][idx]
        item["bb_lower"] = bb["lower"][idx]
        item["atr14"] = atr14_vals[idx]
        series.append(item)

    metrics.inc("indicator_ready")

    if _bus is not None:
        ind_evt = Event(
            name="indicator.ready",
            payload={
                "symbol": symbol,
                "interval": interval,
                "series": series,
                "meta": {
                    "included": [
                        "ema_fast",
                        "ema_slow",
                        "rsi",
                        "macd",
                        "macd_signal",
                        "macd_hist",
                        "sma20",
                        "cci20",
                        "bb_mid",
                        "bb_upper",
                        "bb_lower",
                        "atr14",
                    ]
                },
            },
            correlation_id=evt.correlation_id,
        )
        await _bus.publish_event(ind_evt)


async def on_price_tick(evt: Event) -> None:
    # Reserved for live per-tick updates (future phase).
    metrics.inc("price_tick")


def register_indicator_handlers(bus: MessageBus) -> None:
    global _bus
    _bus = bus
    bus.register_event_handler("market.ohlcv.ready", on_market_ohlcv_ready)
    bus.register_event_handler("price.tick", on_price_tick)
