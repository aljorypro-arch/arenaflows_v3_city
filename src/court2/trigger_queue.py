"""
📋 Court Trigger Queue
=======================

قائمة انتظار الأحداث المحفزة للمحكمة السيادية.
"""

import logging
from typing import List, Optional
from datetime import datetime, timedelta
from collections import deque

from src.court2.event_types import CourtEvent, TriggerReason

logger = logging.getLogger("ArenaFlows.Court.TriggerQueue")

class CourtTriggerQueue:
    """
    📋 قائمة انتظار أحداث المحكمة.
    
    تدير الأحداث المعلقة وتقرر متى يجب انعقاد جلسة.
    """
    
    def __init__(self, cooldown_minutes: int = 15):
        """
        تهيئة قائمة الانتظار.
        
        Args:
            cooldown_minutes: الحد الأدنى بين جلستين (بالدقائق)
        """
        self.pending_events: deque[CourtEvent] = deque()
        self.cooldown_minutes = cooldown_minutes
        self.last_session_time: Optional[datetime] = None
        
        logger.info(f"📋 CourtTriggerQueue initialized (cooldown={cooldown_minutes}m)")
    
    def add_event(self, event: CourtEvent):
        """
        إضافة حدث إلى قائمة الانتظار.

        Args:
            event: الحدث المراد إضافته
        """
        self.pending_events.append(event)
        priority_label = {1: "عادي", 2: "مهم", 3: "🚨 طارئ"}.get(event.priority, "غير محدد")
        logger.info(
            f"➕ حدث جديد في الطابور: [{event.event_type.value}] "
            f"@ {event.price:.2f} | الأولوية: {priority_label} "
            f"| إجمالي الطابور: {len(self.pending_events)}"
        )
    
    def should_convene_court(self, current_time: datetime) -> bool:
        """
        التحقق مما إذا كان يجب انعقاد جلسة المحكمة.
        
        Args:
            current_time: الوقت الحالي
            
        Returns:
            True إذا كان يجب انعقاد الجلسة
        """
        # 1. لا توجد أحداث معلقة
        if len(self.pending_events) == 0:
            return False
        
        # 2. التحقق من Cooldown Period
        if self.last_session_time is not None:
            time_since_last = (current_time - self.last_session_time).total_seconds() / 60
            if time_since_last < self.cooldown_minutes:
                logger.debug(f"⏳ Cooldown active: {time_since_last:.1f}m < {self.cooldown_minutes}m")
                return False
        
        # 3. توجد أحداث ومرت فترة Cooldown
        logger.info(f"✅ Court should convene ({len(self.pending_events)} pending events)")
        return True

    def get_skip_reason(self, current_time: datetime) -> str:
        """
        تحديد السبب الدقيق لعدم انعقاد المحكمة.

        Returns:
            نص وصفي بسبب التخطي ومحتوى الطابور الحالي.
        """
        if len(self.pending_events) == 0:
            return "QUEUE_EMPTY — لا توجد أحداث هيكلية معلقة في الطابور."

        if self.last_session_time is not None:
            time_since_last = (current_time - self.last_session_time).total_seconds() / 60
            remaining = self.cooldown_minutes - time_since_last
            events_summary = ", ".join(
                [f"{e.event_type.value}@{e.price:.2f}" for e in self.pending_events]
            )
            return (
                f"COOLDOWN_ACTIVE — بقي {remaining:.1f} دقيقة للتبريد. "
                f"الأحداث المعلقة ({len(self.pending_events)}): [{events_summary}]"
            )

        return "UNKNOWN — حالة غير متوقعة."
    
    def get_trigger_reason(self, current_time: datetime) -> Optional[TriggerReason]:
        """
        الحصول على سبب انعقاد الجلسة.
        
        Args:
            current_time: الوقت الحالي
            
        Returns:
            TriggerReason أو None
        """
        if len(self.pending_events) == 0:
            return None
        
        # جمع جميع الأحداث المعلقة
        events = list(self.pending_events)
        
        # أقدم حدث هو الحدث الرئيسي
        first_event = events[0]
        time_since_first = (current_time - first_event.timestamp).total_seconds()
        
        # أعلى أولوية هي الحدث الرئيسي (إذا كانت الأولويات مختلفة)
        primary_event = max(events, key=lambda e: e.priority)
        
        trigger = TriggerReason(
            events=events,
            total_pending=len(events),
            primary_event=primary_event,
            time_since_first_event=time_since_first
        )
        
        logger.info(f" trigger: {trigger}")
        return trigger
    
    def clear_queue(self, session_time: datetime):
        """
        تفريغ قائمة الانتظار بعد انعقاد جلسة.
        
        Args:
            session_time: وقت انعقاد الجلسة
        """
        cleared_count = len(self.pending_events)
        self.pending_events.clear()
        self.last_session_time = session_time
        
        logger.info(f"🧹 Queue cleared ({cleared_count} events processed)")
    
    def get_pending_count(self) -> int:
        """الحصول على عدد الأحداث المعلقة."""
        return len(self.pending_events)
    
    def peek_oldest_event(self) -> Optional[CourtEvent]:
        """الحصول على أقدم حدث دون إزالته."""
        if len(self.pending_events) > 0:
            return self.pending_events[0]
        return None
    
    def remove_old_events(self, max_age_minutes: int = 60, current_time: datetime = None):
        """
        إزالة الأحداث القديمة جداً (تنظيف تلقائي).
        
        Args:
            max_age_minutes: أقصى عمر للحدث (بالدقائق)
            current_time: الوقت الحالي
        """
        if current_time is None:
            current_time = datetime.now()
        
        cutoff_time = current_time - timedelta(minutes=max_age_minutes)
        
        original_count = len(self.pending_events)
        self.pending_events = deque([
            e for e in self.pending_events 
            if e.timestamp >= cutoff_time
        ])
        
        removed = original_count - len(self.pending_events)
        if removed > 0:
            logger.warning(f"🗑️ Removed {removed} stale events (older than {max_age_minutes}m)")
