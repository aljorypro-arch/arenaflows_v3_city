from typing import List, Dict, Any
from statistics import mean
from src.governor.state_machine import RegimeType, SovereignState


class RegimeSensor:

    # ===============================
    # SAFE ATTRIBUTE ACCESS
    # ===============================
    def _value(self, s, key, default=0):

        if isinstance(s, dict):
            return s.get(key, default)

        return getattr(s, key, default)

    # ===============================
    # ENERGY DECAY
    # ===============================
    def _energy_decay(self, swings):

        prices = [
            self._value(s, "price", 0)
            for s in swings
        ]
        
        sizes = [abs(prices[i] - prices[i-1]) for i in range(1, len(prices))]

        if len(sizes) < 6:
            return 0.5

        return mean(sizes[-3:]) / max(
            mean(sizes[-6:-3]),
            1e-6
        )

    # ===============================
    # TEMPORAL EXPANSION
    # ===============================
    def _temporal_expansion(self, swings):

        times = [
            self._value(s, "timestamp", None)
            for s in swings
        ]

        times = [t for t in times if t is not None]

        if len(times) < 6:
            return 0.5

        deltas = []

        for i in range(1, len(times)):

            dt = times[i] - times[i - 1]

            # ✅ pandas Timedelta
            if hasattr(dt, "total_seconds"):
                dt = dt.total_seconds()

            # ✅ numpy timedelta64
            elif hasattr(dt, "astype"):
                dt = dt.astype("timedelta64[s]").astype(float)

            deltas.append(float(dt))

        return mean(deltas[-3:]) / max(
            mean(deltas[-6:-3]),
            1e-6
        )

    # ===============================
    # DIRECTION ENTROPY
    # ===============================
    def _direction_entropy(self, swings):

        dirs = []

        for s in swings[-6:]:
            t = self._value(s, "type", None)

            if t == "HIGH":
                dirs.append(1)
            elif t == "LOW":
                dirs.append(-1)

        if len(dirs) < 2:
            return 0.5

        flips = sum(
            1 for i in range(1, len(dirs))
            if dirs[i] != dirs[i - 1]
        )

        return flips / len(dirs)

    # ===============================
    # COMPRESSION PRESSURE
    # ===============================
    def _compression_pressure(self, swings):

        prices = [
            self._value(s, "price", 0)
            for s in swings[-6:]
        ]

        if not prices:
            return 0

        spread = max(prices) - min(prices)

        return 1 / max(spread, 1e-6)

    # ===============================
    # MAIN ANALYZER
    # ===============================
    def analyze(self, swings: List[Any]) -> SovereignState:

        if len(swings) < 10:
            return SovereignState(
                RegimeType.TRANSITION,
                0.3,
                False
            )

        energy = self._energy_decay(swings)
        temporal = self._temporal_expansion(swings)
        entropy = self._direction_entropy(swings)
        compression = self._compression_pressure(swings)

        flashback_risk = min(
            1.0,
            (1 - energy) * 0.35 +
            temporal * 0.25 +
            entropy * 0.2 +
            compression * 0.2
        )

        if flashback_risk > 0.75:
            regime = RegimeType.TREND_EXHAUSTION
        elif energy > 1.2:
            regime = RegimeType.TREND
        elif energy < 0.7:
            regime = RegimeType.RANGE
        else:
            regime = RegimeType.TRANSITION

        return SovereignState(
            regime=regime,
            flashback_risk=flashback_risk,
            collapse_imminent=flashback_risk > 0.8
        )