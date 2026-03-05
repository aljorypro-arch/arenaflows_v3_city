import asyncio
import logging
import sys
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

# إعداد السجلات الأساسية
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)

class JudgeAgent(BaseAgent):
    """وكيل تجريبي يمثل 'قاضي' في النظام."""
    async def setup(self) -> None:
        self.subscribe("market.data", self.on_market_data)
        self.logger.info("القاضي جاهز لمراقبة السوق.")

    async def on_market_data(self, event: ArenaEvent) -> None:
        price = event.payload.get("price")
        self.logger.info(f"تلقيت بيانات سوق: السعر الآن {price}")
        if price > 100:
            await self.emit("judge.verdict", {"action": "BUY", "reason": "High Momentum"})

class ExecutorAgent(BaseAgent):
    """وكيل تجريبي يمثل 'منفذ' صفقات."""
    async def setup(self) -> None:
        self.subscribe("judge.verdict", self.on_verdict)
        self.logger.info("المنفذ جاهز لاستلام الأوامر.")

    async def on_verdict(self, event: ArenaEvent) -> None:
        action = event.payload.get("action")
        self.logger.info(f"🔨 تنفيذ أمر: {action} بناءً على قرار من {event.sender}")

async def main():
    # 1. إنشاء الناقل المركزي
    bus = MessageBus()
    
    # 2. إنشاء الوكلاء
    judge = JudgeAgent("KingJudge", bus)
    executor = ExecutorAgent("ArenaBoss", bus)
    
    # 3. تشغيل الوكلاء
    await judge.run()
    await executor.run()
    
    # 4. تشغيل الناقل في خلفية المهمة
    bus_task = asyncio.create_task(bus.start())
    
    # 5. محاكاة وصول بيانات سوق
    print("\n--- بدء محاكاة الأحداث ---")
    await bus.publish("market.data", {"price": 105.5}, sender="Simulator")
    
    # انتظار قليلاً لرؤية النتائج
    await asyncio.sleep(1)
    
    # إغلاق النظام
    await bus.stop()
    bus_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())
