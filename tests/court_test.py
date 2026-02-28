"""
⚖️ اختبار المحكمة العليا (Court Kernel Test)
-------------------------------------------
يتحقق هذا الملف من قدرة 'نواة المحكمة' (Court Kernel) على استقبال 
النيات التداولية من الاستراتيجيات، وجمع شهادات القضاة، وإصدار أحكام نهائية.
"""
import asyncio
import logging
import sys
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
from src.court.kernel import CourtKernel
from src.court.mizan import Testimony

# إعداد السجلات
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)

class MockJudge(BaseAgent):
    """
    قاضي وهمي (Mock Judge) للأغراض الاختبارية.
    
    يقوم هذا القاضي بالموافقة التلقائية على أي طلب شهادة بـ 'ثقة عالية' 
    لاختبار قدرة المحكمة على معالجة الردود.
    """
    async def setup(self) -> None:
        self.subscribe("court.request_testimony", self.on_request)

    async def on_request(self, event: ArenaEvent) -> None:
        # القاضي يوافق بثقة عالية
        await self.emit("court.testimony", {
            "intent_id": event.payload["intent_id"],
            "action": event.payload["action"],
            "confidence": 0.85
        })

async def main() -> None:
    """
    الدالة الرئيسية لمحاكاة جلسة قضائية كاملة.
    
    المراحل:
    1. تفعيل المحكمة العليا.
    2. استدعاء قضاة وهميين (Wave & Context).
    3. رفع نية شراء لبتكوين ومراقبة إصدار الحكم.
    """
    bus = MessageBus()
    
    # 1. تشغيل المحكمة
    court = CourtKernel("HighCourt", bus)
    await court.run()
    
    # 2. تشغيل قضاة (نحاكي وجود قاضيين فقط وغياب الثالث)
    wave_judge = MockJudge("WaveAgent", bus)
    context_judge = MockJudge("ContextEngine", bus)
    await wave_judge.run()
    await context_judge.run()
    
    bus_task = asyncio.create_task(bus.start())
    
    print("\n--- 1. رفع قضية تداول (BUY BTC) من استراتيجية 'GoldenWave' ---")
    await bus.publish("court.intent", {
        "action": "BUY",
        "symbol": "BTC",
        "confidence": 0.7
    }, sender="GoldenWave")
    
    # انتظار الحكم
    await asyncio.sleep(2)
    
    # إغلاق
    await bus.stop()
    bus_task.cancel()

if __name__ == "__main__":
    from src.core.agent import BaseAgent
    asyncio.run(main())
