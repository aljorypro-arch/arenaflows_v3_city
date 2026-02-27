# src/court/types.py
from dataclasses import dataclass
from typing import Literal, Dict, Any, List, Optional
from datetime import datetime

Decision = Literal["BUY", "SELL", "WAIT", "EXIT"]
Mode = Literal["NORMAL", "DEGRADED", "EMERGENCY"]

@dataclass
class JudgeVote:
    judge_id: str
    decision: Decision
    confidence: float
    weight: float
    justification: str | None = None
    sovereign_filter: str | None = "APPROVED"

@dataclass
class CourtVerdict:
    decision: Decision
    confidence: float
    consensus_ratio: float
    strong_conflict: bool
    mode: Mode
    timestamp: float

@dataclass
class MarketVector:
    """
    ناقل السوق (Market Vector)
    يحمل البيانات اللحظية والتاريخية اللازمة للقضاة.
    """
    trend: float = 0.0
    volatility: float = 0.0
    liquidity: float = 0.0
    funding_rate: float = 0.0
    news_risk: float = 0.0
    
    # بيانات إضافية للتحليل الفني المتقدم
    df: Any = None  # pandas.DataFrame
    candles: List = None # raw candles list
    events: List = None # Current structural events list (Added for consensus bridge)
