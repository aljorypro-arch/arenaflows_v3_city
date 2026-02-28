
from datetime import datetime, time
import pytz
import asyncio
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class ChronosGate_V3:
    """
    ⏳ Chronos Gate V3 (The Time Keeper)
    Simplified for Sovereign Council V3.
    Acts as a synchronous 'Permission Layer'.
    """
    def __init__(self):
        # 🕰️ Define Gold Windows (UTC)
        # London: 08:00 - 16:00 UTC
        # New York: 13:00 - 21:00 UTC
        # Overlap: 13:00 - 16:00 UTC (The Golden Hour)
        self.windows = [
            {"name": "LONDON", "start": time(8, 0), "end": time(16, 0)},
            {"name": "NEW_YORK", "start": time(13, 0), "end": time(21, 0)},
        ]
        self.manual_override = False # Used for admin bypass

    def check_access(self, current_dt: datetime = None) -> dict:
        """
        Checks if the current time is within a Gold Window.
        Returns detailed status dict.
        """
        if self.manual_override:
            return {"status": "OPEN", "reason": "ADMIN_OVERRIDE", "window": "ALL"}

        # Use provided time or current UTC
        if current_dt is None:
            now_utc = datetime.now(pytz.UTC).time()
        else:
            # Ensure we are checking TIME part
            now_utc = current_dt.time() if isinstance(current_dt, datetime) else current_dt

        active_windows = []
        for window in self.windows:
            if window["start"] <= now_utc <= window["end"]:
                active_windows.append(window["name"])

        if active_windows:
            return {
                "status": "OPEN", 
                "reason": "GOLD_WINDOW", 
                "window": "+".join(active_windows)
            }
        else:
            return {
                "status": "CLOSED", 
                "reason": "LOW_LIQUIDITY", 
                "window": "NONE"
            }

    def get_market_session(self) -> str:
        """Helper to just get the session name string"""
        result = self.check_access()
        return result.get("window", "NONE")

class ChronosAgentV3(BaseAgent):
    """
    وكيل حارس الزمن المطور (Chronos Agent V3).
    يعمل كـ Wrapper لـ ChronosGate_V3 ليتناسب مع هيكلية الوكلاء (BaseAgent).
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.gate = ChronosGate_V3()
        self.simulated_time = None

    async def setup(self):
        self.logger.info("⏳ حارس الزمن V3 مستيقظ.. ينفذ بروتوكول النوافذ الذهبية الجديد.")
        self.subscribe("chronos.set_sim_time", self.on_set_sim_time)
        self.subscribe("court.request_testimony", self.on_court_request)

    async def on_court_request(self, event: ArenaEvent):
        """الإدلاء بالشهادة الزمنية بناءً على منطق V3."""
        payload = event.payload
        case_id = payload.get("case_id")
        timestamp = payload.get("timestamp")

        # تحويل التوقيت الممرر من القضية (Flashback)
        current_dt = None
        if timestamp:
            try:
                if isinstance(timestamp, str):
                    current_dt = datetime.fromisoformat(timestamp)
                else:
                    current_dt = timestamp
            except:
                pass

        # استخدام الوقت المحاكى المحلي إذا لم يتوفر توقيت في القضية
        if not current_dt and self.simulated_time:
            current_dt = self.simulated_time

        status = self.gate.check_access(current_dt)
        
        action = "BUY" if status["status"] == "OPEN" else "WAIT"
        # بموجب الميزان V3: WAIT تعني حجب الصفقة، BUY تعني السماح بالاستمرار
        
        await self.emit("court.testimony", {
            "case_id": case_id,
            "action": action,
            "confidence": 1.0,
            "reason": f"V3 Gate: {status['status']} ({status['reason']}) | Window: {status['window']}"
        })

    async def on_set_sim_time(self, event: ArenaEvent):
        """تحديث الوقت الوهمي للاختبارات."""
        time_str = event.payload.get("time")
        if time_str:
            try:
                 self.simulated_time = datetime.strptime(time_str, "%H:%M")
                 self.logger.warning(f"⏳ قفزة زمنية محاكية: {time_str}")
            except:
                 pass
        else:
            self.simulated_time = None
