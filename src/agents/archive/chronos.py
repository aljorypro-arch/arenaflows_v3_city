import asyncio
from datetime import datetime, time, timedelta
import pytz
from typing import Dict
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class ChronosGate(BaseAgent):
    """
    وكيل حارس الزمن (Chronos Gate) المتطور.
    المسؤول عن إنفاذ السيادة الزمانية، ميثاق الصمت، وفترة الاختبار.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.windows = [
            {"name": "LONDON", "start": time(8, 0), "end": time(16, 0)},
            {"name": "NEW_YORK", "start": time(13, 0), "end": time(21, 0)},
        ]
        self.is_gold_window = False
        self.simulated_time = None
        
        # بروتوكول الصمت (Silence Protocol)
        self.silence_mandate = False
        self.mandate_reason = None
        self.start_timestamp = None
        self.ttl_minutes = 0
        self.is_probation = False # فترة الاختبار

    async def setup(self):
        self.logger.info("⏳ حارس الزمن مستيقظ الآن.. يراقب نوافذ الذهب ومواثيق الصمت.")
        self.subscribe("chronos.set_sim_time", self.on_set_sim_time)
        self.subscribe("court.request_testimony", self.on_court_request)
        self._task = asyncio.create_task(self.time_watcher())

    async def on_court_request(self, event: ArenaEvent):
        """الإدلاء بالحكم الزماني النهائي."""
        case_id = event.payload.get("case_id")
        
        if self.silence_mandate:
            # استخدام الأمر السيادي الذي يحمي السمعة
            action = "DO_NOT_TRADE"
            conf = 1.0
            reason = f"🛑 أمر صمت سيادي نشط: {self.mandate_reason}"
        elif self.is_probation:
            action = "WAIT"
            conf = 0.8
            reason = "⚠️ فترة اختبار نشطة (Probation Mode): العودة بحذر."
        else:
            action = "HOLD" if not self.is_gold_window else "BUY"
            conf = 1.0 if not self.is_gold_window else 0.5
            reason = "Trading forbidden outside Gold Windows" if not self.is_gold_window else "Within Gold Window"

        await self.emit("court.testimony", {
            "case_id": case_id,
            "action": action,
            "confidence": conf,
            "reason": reason
        })

    async def on_set_sim_time(self, event: ArenaEvent):
        """تحديد وقت وهمي للاختبار."""
        time_str = event.payload.get("time")
        if time_str:
            self.simulated_time = datetime.strptime(time_str, "%H:%M").time()
            self.logger.warning(f"⏳ تم تفعيلة وضع قفزة الزمن! الوقت المحاكى: {time_str}")
        else:
            self.simulated_time = None
            self.logger.info("♻️ العودة للوقت الحقيقي.")

    async def impose_silence(self, reason: str, ttl: int):
        """فرض 'ميثاق الصمت' السيادي."""
        self.silence_mandate = True
        self.mandate_reason = reason
        self.ttl_minutes = ttl
        self.start_timestamp = datetime.now(pytz.UTC)
        self.logger.warning(f"🛑 تم فرض ميثاق الصمت: {reason} لمدة {ttl} دقيقة.")
        await self.emit("chronos.silence_mandate", {"status": "IMPOSED", "reason": reason})

    async def lift_silence(self):
        """رفع الصمت وبدء الاختبار تلقائياً."""
        self.silence_mandate = False
        self.logger.warning("✅ تم رفع ميثاق الصمت.. الدخول في فترة الاختبار.")
        await self.emit("chronos.silence_mandate", {"status": "LIFTED"})
        asyncio.create_task(self.enter_probation_mode())

    async def enter_probation_mode(self):
        """اختبار الساحة لمدة 5 دقائق (غير معطل للنظام)."""
        self.is_probation = True
        await self.emit("chronos.probation_mode", {"status": "ACTIVE"})
        await asyncio.sleep(300) 
        self.is_probation = False
        self.logger.info("✅ انتهت فترة الاختبار، المحكمة كاملة السيادة الآن.")

    async def time_watcher(self):
        """مراقبة النوافذ ورفع الصمت آلياً."""
        while True:
            # استخدام الوقت المحاكى إذا وجد، وإلا الوقت الحقيقي
            now_utc = self.simulated_time if self.simulated_time else datetime.now(pytz.UTC).time()
            
            # فحص النوافذ
            in_window = False
            for window in self.windows:
                if window["start"] <= now_utc <= window["end"]:
                    in_window = True
                    break

            if in_window != self.is_gold_window:
                self.is_gold_window = in_window
                status = "OPEN" if in_window else "CLOSED"
                await self.emit("chronos.window_status", {"status": status})
                self.logger.warning(f"⏰ تغير حالة نافذة التداول: {status}")
            
            # رفع الصمت تلقائياً عند انتهاء الوقت الـ TTL
            if self.silence_mandate and self.start_timestamp:
                elapsed = (datetime.now(pytz.UTC) - self.start_timestamp).total_seconds() / 60
                if elapsed >= self.ttl_minutes:
                    await self.lift_silence()

            await asyncio.sleep(60)

    def check_access(self) -> bool:
        """فحص سريع للصلاحية الزمنية (يستخدم من قبل القضاة)."""
        return self.is_gold_window and not self.silence_mandate
