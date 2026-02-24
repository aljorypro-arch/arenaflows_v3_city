from enum import Enum
from dataclasses import dataclass


class RegimeType(Enum):
    TREND = "TREND"
    RANGE = "RANGE"
    TRANSITION = "TRANSITION"
    INSTABILITY = "INSTABILITY"
    TREND_EXHAUSTION = "TREND_EXHAUSTION"


@dataclass
class SovereignState:
    regime: RegimeType
    flashback_risk: float
    collapse_imminent: bool