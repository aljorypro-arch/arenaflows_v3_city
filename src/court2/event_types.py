"""
🎯 Event Types for Court System
==================================

تعريفات أنواع الأحداث البنيوية التي تحفز المحكمة السيادية.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum

class EventType(Enum):
    """أنواع الأحداث البنيوية."""
    
    # Swing Events
    SWING_HIGH_FORMED = "swing_high_formed"
    SWING_LOW_FORMED = "swing_low_formed"
    SWING_REVERSAL = "swing_reversal"
    
    # MACD Events
    MACD_BULLISH_CROSS = "macd_bullish_cross"
    MACD_BEARISH_CROSS = "macd_bearish_cross"
    MACD_DIVERGENCE = "macd_divergence"
    
    # Structural Events
    STRUCTURE_BREAK_BULL = "structure_break_bull"
    STRUCTURE_BREAK_BEAR = "structure_break_bear"
    TREND_CHANGE = "trend_change"
    ORDER_BLOCK = "order_block"
    
    # Volatility Events
    VOLATILITY_SPIKE = "volatility_spike"
    CHOP_DETECTED = "chop_detected"
    
    # Manual Trigger
    MANUAL_TRIGGER = "manual_trigger"
    
    # Truth Mining Events
    TRUTH_GATE = "truth_gate"

@dataclass
class CourtEvent:
    """
    حدث محكمة (Court Event).
    
    يمثل حدثاً بنيوياً يستحق انعقاد جلسة محكمة.
    """
    event_type: EventType
    symbol: str
    timestamp: datetime
    price: float
    metadata: Dict[str, Any]
    
    # معلومات إضافية
    detector_name: Optional[str] = None
    priority: int = 1  # 1 = عادي, 2 = مهم, 3 = طارئ
    
    def __post_init__(self):
        """التحقق من صحة البيانات."""
        if isinstance(self.event_type, str):
            self.event_type = EventType(self.event_type)
    
    def to_dict(self) -> Dict[str, Any]:
        """تحويل إلى قاموس."""
        return {
            "event_type": self.event_type.value,
            "symbol": self.symbol,
            "timestamp": self.timestamp.isoformat(),
            "price": self.price,
            "metadata": self.metadata,
            "detector_name": self.detector_name,
            "priority": self.priority
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CourtEvent':
        """إنشاء من قاموس."""
        return cls(
            event_type=EventType(data["event_type"]),
            symbol=data["symbol"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            price=data["price"],
            metadata=data["metadata"],
            detector_name=data.get("detector_name"),
            priority=data.get("priority", 1)
        )
    
    def __str__(self) -> str:
        """تمثيل نصي."""
        return f"CourtEvent({self.event_type.value}, {self.symbol} @ {self.price}, priority={self.priority})"

@dataclass
class TriggerReason:
    """
    سبب انعقاد الجلسة (Trigger Reason).
    
    يربط بين الأحداث والجلسة التي عُقدت بسببها.
    """
    events: list[CourtEvent]
    total_pending: int
    primary_event: CourtEvent
    time_since_first_event: float  # بالثواني
    
    def to_dict(self) -> Dict[str, Any]:
        """تحويل إلى قاموس."""
        return {
            "event_ids": [e.metadata.get("db_id") for e in self.events if "db_id" in e.metadata],
            "total_pending": self.total_pending,
            "primary_event_type": self.primary_event.event_type.value,
            "time_since_first_event": self.time_since_first_event
        }
    
    def __str__(self) -> str:
        """تمثيل نصي."""
        return f"TriggerReason({len(self.events)} events, primary={self.primary_event.event_type.value})"
