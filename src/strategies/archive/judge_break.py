from typing import Optional, List
import pandas as pd
from .fact_protocol import BaseJudge, Fact

class JudgeBreak(BaseJudge):
    """
    قاضي الكسر البنيوي (Breach Detector).
    يتحقق من كسر آخر مستوى Swing صالح.
    """

    def __init__(self, name: str = "JudgeBreak", bus: any = None, lookback_strength: int = 14):
        super().__init__(name, bus)
        self.last_swing_high = None  # (price, index)
        self.last_swing_low = None   # (price, index)
        self.lookback_strength = lookback_strength

    def _calc_strength(self, data: pd.DataFrame) -> float:
        # قوة محافظة: جسم الشمعة / متوسط المدى
        if len(data) < self.lookback_strength:
            return 0.5
            
        close = data["close"].iloc[-1]
        open_ = data["open"].iloc[-1]
        body = abs(close - open_)
        
        high = data["high"]
        low = data["low"]
        rng = (high - low).tail(self.lookback_strength).mean()
        
        if rng == 0:
            return 0.0
        return float(min(body / rng, 1.0))

    def evaluate(self, data: pd.DataFrame, facts: List[Fact] = []) -> Optional[Fact]:
        if len(data) < 2:
            return None

        # Update confirmed levels from Facts history
        # We iterate to find the most recent LOW and HIGH swings established
        for f in facts:
            if f.type == "SWING":
                if f.payload["swing_type"] == "HIGH":
                    self.last_swing_high = (f.payload["price"], f.payload["index"])
                elif f.payload["swing_type"] == "LOW":
                    self.last_swing_low = (f.payload["price"], f.payload["index"])

        close = float(data["close"].iloc[-1])
        high = float(data["high"].iloc[-1])
        low = float(data["low"].iloc[-1])
        # Use timestamp if available as index
        idx = int(data["timestamp"].iloc[-1]) if "timestamp" in data.columns else int(data.index[-1])

        strength = self._calc_strength(data)

        # --- Break Up ---
        if self.last_swing_high:
            level, lvl_idx = self.last_swing_high
            # Important: Ensure we are not breaking the SAME swing that just formed if we are strictly sequential.
            # But typically break happens after some candles.
            
            if close > level:
                return Fact(
                    type="BREAK",
                    payload={
                        "direction": "UP",
                        "level": float(level),
                        "method": "close",
                        "strength": strength,
                        "index": idx
                    },
                    confidence=0.9,
                    timestamp=idx
                )
            elif high > level:
                # Potential Wick Break
                return Fact(
                    type="BREAK",
                    payload={
                        "direction": "UP",
                        "level": float(level),
                        "method": "wick",
                        "strength": strength * 0.7,
                        "index": idx
                    },
                    confidence=0.7,
                    timestamp=idx
                )

        # --- Break Down ---
        if self.last_swing_low:
            level, lvl_idx = self.last_swing_low
            if close < level:
                return Fact(
                    type="BREAK",
                    payload={
                        "direction": "DOWN",
                        "level": float(level),
                        "method": "close",
                        "strength": strength,
                        "index": idx
                    },
                    confidence=0.9,
                    timestamp=idx
                )
            elif low < level:
                return Fact(
                    type="BREAK",
                    payload={
                        "direction": "DOWN",
                        "level": float(level),
                        "method": "wick",
                        "strength": strength * 0.7,
                        "index": idx
                    },
                    confidence=0.7,
                    timestamp=idx
                )

        return None
