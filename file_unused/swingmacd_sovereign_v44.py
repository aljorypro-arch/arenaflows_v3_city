# ==============================================================================
# 👑 SWINGMACD SOVEREIGN V4 - DETERMINISTIC REGIME ENGINE
# ------------------------------------------------------------------------------
# Stateless • Deterministic • Production-Grade
# ------------------------------------------------------------------------------
# Features:
#   - MACD Core
#   - Optional ATR Adaptive Swing Detection
#   - Structure Engine (HH/HL/LH/LL)
#   - Deterministic Scoring Regime Engine
#   - Chrono-Efficiency (Velocity + Wetra)
#   - Fatigue Index (Velocity Decay)
#   - 50% Structural Barrier
#   - Regime Stability Counter
# ==============================================================================

import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Literal


# ==============================================================================
# 📊 DATA MODELS
# ==============================================================================

@dataclass
class SwingPoint:
    index: int
    timestamp: any
    type: str  # HIGH / LOW
    price: float
    histogram: float

    structure: str = "UNKNOWN"
    velocity: float = 0.0
    wetra: float = 0.0
    time_delta: int = 0


@dataclass
class MarketContext:
    trend: str
    regime: str
    bias: str
    confidence: float

    structure_strength: float
    structure_progression: float

    fatigue_index: float
    efficiency_score: float

    retracement_ratio: float
    is_50_barrier_safe: bool

    regime_stability: int

    alerts: List[str] = field(default_factory=list)


# ==============================================================================
# 👑 MAIN ENGINE
# ==============================================================================

class SwingMACD_Sovereign_V4:

    def __init__(
        self,
        fast_length: int = 12,
        slow_length: int = 26,
        signal_length: int = 9,
        use_atr: bool = False,
        atr_period: int = 14,
        min_swing_size: float = 0.5,
    ):
        self.fast_length = fast_length
        self.slow_length = slow_length
        self.signal_length = signal_length
        self.use_atr = use_atr
        self.atr_period = atr_period
        self.min_swing_size = min_swing_size

    # --------------------------------------------------------------------------
    # CORE INDICATORS
    # --------------------------------------------------------------------------

    def _calculate_macd(self, df: pd.DataFrame):
        close = df["close"]
        ema_fast = close.ewm(span=self.fast_length, adjust=False).mean()
        ema_slow = close.ewm(span=self.slow_length, adjust=False).mean()
        df["macd"] = ema_fast - ema_slow
        df["signal"] = df["macd"].ewm(span=self.signal_length, adjust=False).mean()
        df["histogram"] = df["macd"] - df["signal"]
        return df

    def _calculate_atr(self, df: pd.DataFrame):
        high = df["high"]
        low = df["low"]
        close = df["close"]

        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())

        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        df["atr"] = tr.rolling(self.atr_period).mean()
        return df

    # --------------------------------------------------------------------------
    # ADAPTIVE SWING DETECTION
    # --------------------------------------------------------------------------

    def _detect_swings(self, df: pd.DataFrame):
        df["swing_high"] = False
        df["swing_low"] = False

        hist = df["histogram"].values

        if self.use_atr and "atr" in df:
            volatility_factor = df["atr"].iloc[-1]
            lookback = int(max(3, min(8, volatility_factor)))
        else:
            lookback = 3

        for i in range(lookback, len(df) - lookback):

            if abs(hist[i]) < self.min_swing_size:
                continue

            is_high = all(hist[i] > hist[i - j] for j in range(1, lookback + 1)) and \
                      all(hist[i] > hist[i + j] for j in range(1, lookback + 1))

            is_low = all(hist[i] < hist[i - j] for j in range(1, lookback + 1)) and \
                     all(hist[i] < hist[i + j] for j in range(1, lookback + 1))

            if is_high:
                df.at[df.index[i], "swing_high"] = True

            if is_low:
                df.at[df.index[i], "swing_low"] = True

        return df

    # --------------------------------------------------------------------------
    # STRUCTURE ENGINE
    # --------------------------------------------------------------------------

    def _build_structure(self, raw_swings: List[Dict]) -> List[SwingPoint]:

        structured = []
        last_high = None
        last_low = None

        for i, s in enumerate(raw_swings):

            point = SwingPoint(
                index=s["index"],
                timestamp=s["time"],
                type=s["type"],
                price=s["price"],
                histogram=s["hist"],
            )

            if i > 0:
                prev = structured[-1]
                price_delta = abs(point.price - prev.price)
                time_delta = point.index - prev.index

                point.time_delta = time_delta
                point.velocity = price_delta / time_delta if time_delta > 0 else 0
                point.wetra = np.sqrt(price_delta ** 2 + time_delta ** 2)

            if point.type == "HIGH":
                if last_high is None:
                    point.structure = "H"
                else:
                    point.structure = "HH" if point.price > last_high else "LH"
                last_high = point.price

            if point.type == "LOW":
                if last_low is None:
                    point.structure = "L"
                else:
                    point.structure = "HL" if point.price > last_low else "LL"
                last_low = point.price

            structured.append(point)

        return structured

    # --------------------------------------------------------------------------
    # DETERMINISTIC SCORING ENGINE
    # --------------------------------------------------------------------------

    def _derive_regime(self, swings: List[SwingPoint]):

        alerts = []

        if len(swings) < 4:
            return "NEUTRAL", "NEUTRAL", 0.0, 0.0, 0.0, 1.0, True, 0, alerts

        last_structs = [s.structure for s in swings[-6:]]

        hh = last_structs.count("HH")
        hl = last_structs.count("HL")
        ll = last_structs.count("LL")
        lh = last_structs.count("LH")

        total = max(1, len(last_structs))

        structure_progression = (hh + hl - ll - lh) / total
        structure_strength = abs(structure_progression)

        trend = "BULLISH" if structure_progression > 0 else "BEARISH"

        # Efficiency / Fatigue
        velocities = [s.velocity for s in swings if s.velocity > 0]
        if len(velocities) >= 6:
            recent = np.mean(velocities[-3:])
            previous = np.mean(velocities[-6:-3])
            fatigue_index = 1 - (recent / previous) if previous > 0 else 0
        else:
            fatigue_index = 0

        efficiency_score = 1 - fatigue_index

        # 50% Barrier
        impulse_start = swings[-4].price
        impulse_end = swings[-2].price
        impulse_range = abs(impulse_end - impulse_start)

        retracement = abs(swings[-1].price - impulse_end)
        retracement_ratio = retracement / impulse_range if impulse_range > 0 else 0

        is_50_safe = retracement_ratio < 0.5

        if not is_50_safe:
            alerts.append("50% Barrier Violated")

        # Regime Selection
        if structure_strength > 0.4 and fatigue_index < 0.4:
            regime = "IMPULSE"
            bias = "CONTINUATION"
            confidence = min(1.0, structure_strength + efficiency_score)

        elif structure_strength < 0.2:
            regime = "RANGE"
            bias = "NEUTRAL"
            confidence = 0.5

        elif fatigue_index > 0.5:
            regime = "REVERSAL_WARNING"
            bias = "WEAKENING"
            confidence = 0.6

        else:
            regime = "CORRECTION"
            bias = "PULLBACK"
            confidence = 0.6

        regime_stability = sum(
            1 for s in last_structs if s == last_structs[-1]
        )

        return (
            trend,
            regime,
            bias,
            confidence,
            structure_strength,
            structure_progression,
            fatigue_index,
            efficiency_score,
            retracement_ratio,
            is_50_safe,
            regime_stability,
            alerts,
        )

    # --------------------------------------------------------------------------
    # MAIN ENTRY
    # --------------------------------------------------------------------------

    def calculate(self, df: pd.DataFrame):

        df = df.copy()

        df = self._calculate_macd(df)

        if self.use_atr:
            df = self._calculate_atr(df)

        df = self._detect_swings(df)

        raw_swings = []

        for i, row in df.iterrows():
            if row.get("swing_high", False):
                raw_swings.append({
                    "type": "HIGH",
                    "index": df.index.get_loc(i),
                    "time": i,
                    "price": row["close"],
                    "hist": row["histogram"],
                })

            if row.get("swing_low", False):
                raw_swings.append({
                    "type": "LOW",
                    "index": df.index.get_loc(i),
                    "time": i,
                    "price": row["close"],
                    "hist": row["histogram"],
                })

        structured = self._build_structure(raw_swings)

        (
            trend,
            regime,
            bias,
            confidence,
            structure_strength,
            structure_progression,
            fatigue_index,
            efficiency_score,
            retracement_ratio,
            is_50_safe,
            regime_stability,
            alerts,
        ) = self._derive_regime(structured)

        context = MarketContext(
            trend=trend,
            regime=regime,
            bias=bias,
            confidence=confidence,
            structure_strength=structure_strength,
            structure_progression=structure_progression,
            fatigue_index=fatigue_index,
            efficiency_score=efficiency_score,
            retracement_ratio=retracement_ratio,
            is_50_barrier_safe=is_50_safe,
            regime_stability=regime_stability,
            alerts=alerts,
        )

        if 'timestamp' in df.columns:
            df_export = df.reset_index(drop=True)
        else:
            df_export = df.reset_index()
            if 'index' in df_export.columns:
                df_export = df_export.rename(columns={'index': 'timestamp'})
            elif 'Date' in df_export.columns:
                df_export = df_export.rename(columns={'Date': 'timestamp'})
        
        return {
            "market_context": context,
            "swings": structured,
            "candles": df_export.to_dict("records"),
        }

