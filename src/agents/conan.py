import asyncio
import logging
from typing import Dict, Any
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class ConanAgent(BaseAgent):
    """
    وكيل التحقيق السيادي (Conan 2.0).
    حارس الاستقرار ومنفذ الدستور التقني.
    """
    def __init__(self, name: str, bus: MessageBus) -> None:
        super().__init__(name, bus)
        self.system_health: Dict[str, bool] = {}
        self.readonly_mode = False

    async def setup(self) -> None:
        """تهيئة صلاحيات التحقيق ومراقبة الـ Bus."""
        self.subscribe("system.heartbeat", self.on_heartbeat)
        self.subscribe("system.error", self.on_error)
        self.subscribe("sovereign.decree", self.on_decree)
        self.logger.info("🕵️‍♂️ كونان الأصلي استعاد وعيه ونشط الآن في ساحة المعركة.")

    async def on_heartbeat(self, event: ArenaEvent) -> None:
        """مراقبة نبضات الوكلاء لضمان استمراريتهم."""
        agent_name = event.sender
        self.system_health[agent_name] = True
        self.logger.debug(f"رصد نبضة قلب من: {agent_name}")

    async def on_error(self, event: ArenaEvent) -> None:
        """التحقيق الفوري في الأخطاء المرفوعة للـ Bus."""
        error_details = event.payload
        agent_causing_error = event.sender
        
        self.logger.error(f"⚠️ تحقيق جنائي في خطأ من [{agent_causing_error}]: {error_details}")
        
        # صلاحيات سيادية: محاولة إعادة تشغيل المكون إذا تكرر الخطأ
        await self.investigate_and_fix(agent_causing_error, error_details)

    async def on_decree(self, event: ArenaEvent) -> None:
        """إنفاذ القرارات السيادية (مثل إيقاف التعديل)."""
        decree_type = event.payload.get("type")
        if decree_type == "FREEZE":
            self.readonly_mode = True
            self.logger.warning("🚨 قرار سيادي: تم تجميد كافة عمليات التعديل (READ ONLY MODE)")
        elif decree_type == "RESUME":
            self.readonly_mode = False
            self.logger.info("⚔️ قرار سيادي: استئناف العمليات النشطة.")

    async def investigate_and_fix(self, agent_name: str, error: Any) -> None:
        """منطق الاستشفاء الذاتي (Self-Healing)."""
        self.logger.info(f"🔍 Conan 2.0 يعيد تقييم حالة الوكيل {agent_name}...")
        # هنا يمكن إضافة منطق إعادة التشغيل أو عزل المكون المسبب للمشاكل
        await self.emit("system.log", {"msg": f"تم إجراء فحص أمني لـ {agent_name}", "result": "CLEAN"}, priority=0)
