import asyncio
import logging
from datetime import datetime, timedelta
from typing import Callable, Optional, List

# إعداد الـ Logger
logger = logging.getLogger("ArenaFlows.Core.Scheduler")

class SovereignScheduler:
    """
    🕰️ القلب النابض للمدينة (The Heartbeat).
    مسؤول عن إيقاظ المجلس في أوقات محددة بدقة (XX:00, XX:05, ...).
    """
    def __init__(self, interval_minutes: int = 5):
        self.interval_minutes = interval_minutes
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._callbacks: List[Callable] = []

    def register_callback(self, callback: Callable):
        """تسجيل وظيفة ليتم استدعاؤها مع كل دقة قلب."""
        self._callbacks.append(callback)

    async def start(self):
        """بدء نبض القلب."""
        self._running = True
        logger.info(f"🕰️ تم تشغيل المجدول السيادي. الفاصل الزمني: {self.interval_minutes} دقائق.")
        self._task = asyncio.create_task(self._loop())

    async def stop(self):
        """إيقاف القلب (يستخدم عند إغلاق النظام)."""
        self._running = False
        if self._task:
            self._task.cancel()
        logger.info("🛑 تم إيقاف المجدول السيادي.")

    async def _loop(self):
        while self._running:
            # 1. حساب الوقت المتبقي للجلسة القادمة
            now = datetime.now()
            # المعادلة: الدقيقة القادمة من مضاعفات الفاصل الزمني
            next_minute_slot = (now.minute // self.interval_minutes + 1) * self.interval_minutes
            
            # معالجة انتقالة الساعة (مثلاً 60 دقيقة تصبح 00 في الساعة القادمة)
            next_run = now.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=next_minute_slot)

            wait_seconds = (next_run - now).total_seconds()
            
            # التأكد من عدم الانتظار وقتاً سالباً (حماية)
            if wait_seconds < 0:
                wait_seconds = 0.5 

            logger.info(f"⏳ النوم لمدة {wait_seconds:.1f} ثانية حتى الجلسة القادمة ({next_run.strftime('%H:%M:%S')})...")
            
            try:
                await asyncio.sleep(wait_seconds)
            except asyncio.CancelledError:
                break

            # 2. وقت الاستيقاظ! (GONG)
            logger.info(f"🔔 جرس المجلس يدق! بدء الجلسة في {datetime.now().strftime('%H:%M:%S')}")
            
            # 3. استدعاء الجميع
            for callback in self._callbacks:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback()
                    else:
                        callback()
                except Exception as e:
                    logger.error(f"❌ خطأ في تنفيذ جدول الأعمال: {e}")

            # انتظار قصير لضمان عدم التكرار في نفس الثانية
            await asyncio.sleep(1)
