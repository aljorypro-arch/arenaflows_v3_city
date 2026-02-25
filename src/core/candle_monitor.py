"""
🕐 Sovereign Candle Monitor
============================

مراقب إغلاق الشموع - يربط بين Event System والمحكمة.
"""

import asyncio
import logging
from typing import Callable, Optional
from datetime import datetime

logger = logging.getLogger("ArenaFlows.Core.CandleMonitor")

class SovereignCandleMonitor:
    """
    🕐 مراقب إغلاق الشموع (Candle Close Monitor).
    
    يراقب إغلاق الشموع ويطلق المحكمة إذا كانت هناك أحداث معلقة.
    """
    
    def __init__(self, timeframe_minutes: int = 15):
        """
        تهيئة المراقب.
        
        Args:
            timeframe_minutes: فترة الشموع بالدقائق
        """
        self.timeframe_minutes = timeframe_minutes
        self.last_candle_close_time: Optional[datetime] = None
        self.on_candle_close_callback: Optional[Callable] = None
        
        logger.info(f"🕐 SovereignCandleMonitor initialized ({timeframe_minutes}m timeframe)")
    
    def set_callback(self, callback: Callable):
        """
        تعيين دالة استرجاع لإطلاقها عند إغلاق الشمعة.
        
        Args:
            callback: دالة ستُستدعى عند إغلاق الشمعة
        """
        self.on_candle_close_callback = callback
        logger.info(f"✅ Candle close callback registered")
    
    async def check_candle_close(self, current_time: datetime):
        """
        التحقق مما إذا أُغلقت شمعة جديدة.
        
        Args:
            current_time: الوقت الحالي
        """
        # حساب وقت إغلاق الشمعة (تقريباً إلى أقرب 15 دقيقة مثلاً)
        current_candle_close = self._round_to_timeframe(current_time)

        # ✅ FIX: عند أول تشغيل — نضبط للفترة السابقة حتى ينعقد المجلس فور تغيّر الشمعة
        if self.last_candle_close_time is None:
            from datetime import timedelta
            prev_period = current_candle_close - timedelta(minutes=self.timeframe_minutes)
            self.last_candle_close_time = prev_period
            logger.info(f"🕐 CandleMonitor ready. Waiting for next {self.timeframe_minutes}m candle after {prev_period.strftime('%H:%M')}")
            return
        
        if current_candle_close > self.last_candle_close_time:
            # شمعة جديدة أُغلقت!
            logger.info(f"🕐 Candle closed at {current_candle_close}")
            
            # تحديث الوقت
            self.last_candle_close_time = current_candle_close
            
            # استدعاء Callback
            if self.on_candle_close_callback:
                try:
                    # دعم async و sync callbacks
                    result = self.on_candle_close_callback(current_candle_close)
                    if asyncio.iscoroutine(result):
                        await result
                except Exception as e:
                    logger.error(f"❌ Error in candle close callback: {e}")
                    import traceback
                    traceback.print_exc()
    
    def _round_to_timeframe(self, dt: datetime) -> datetime:
        """
        تقريب الوقت إلى أقرب timeframe.
        
        Args:
            dt: الوقت المراد تقريبه
            
        Returns:
            الوقت المقرّب
        """
        # تقريب الدقائق إلى أقرب timeframe
        minutes = (dt.minute // self.timeframe_minutes) * self.timeframe_minutes
        
        return dt.replace(minute=minutes, second=0, microsecond=0)
    
    def force_trigger(self, current_time: datetime):
        """
        إطلاق Callback يدوياً (للاختبار أو الطوارئ).
        
        Args:
            current_time: الوقت الحالي
        """
        logger.warning(f"⚠️ Forcing candle close trigger at {current_time}")
        
        if self.on_candle_close_callback:
            self.on_candle_close_callback(current_time)
