import asyncio
import logging
import sys
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
from src.core.ai_bridge import AIBridge, TAInterface

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(name)s - %(message)s')

class SovereignLightAgent(BaseAgent):
    """
    نسخة يدوية مصححة من الوكيل المترجم للاستعراض.
    تظهر كيف يتحدث الوكيل مع الذكاء الاصطناعي.
    """
    async def setup(self):
        self.subscribe('market.data', self.on_tick)
        self.logger.info("وكيل 'نور السيادة' جاهز لبدء الاستشارات الذكية.")

    async def on_tick(self, event):
        # 1. استخدام self.ta لحساب المؤشرات
        trend_ema = await self.ta.ema(None, 20)
        current_price = 43000.0 # محاكاة سعر
        
        # 2. استخدام self.ai لاستشارة العقل السيادي
        prompt = f"سعر البيتكوين {current_price} والمتوسط هو {trend_ema}. هل الوضع آمن للشراء؟"
        market_vibe = await self.ai.ask(prompt)
        
        self.logger.info(f"الذكاء الاصطناعي رد بـ: {market_vibe}")
        
        # 3. اتخاذ القرار القضائي (intent)
        if current_price > trend_ema and market_vibe == "YES":
            self.logger.info("⚔️ تم رصد فرصة سيادية! إرسال نية الشراء للمحكمة...")
            await self.emit('court.intent', {
                "action": "BUY", 
                "confidence": 0.85, 
                "basis": "EMA + AI Approval"
            })

async def main():
    bus = MessageBus()
    agent = SovereignLightAgent("SovereignLight", bus)
    
    # محاكي المحكمة لرؤية استلام القرار
    def court_monitor(event):
        print(f"\n[المحكمة العليا] ⚖️ استلمت نية تداول: {event.payload['action']} من {event.sender}")
        print(f"[المحكمة العليا] التحليل المرفق: {event.payload['basis']}")

    bus.subscribe('court.intent', court_monitor)
    
    await agent.run()
    bus_task = asyncio.create_task(bus.start())
    
    print("\n--- بدء محاكاة نبض السوق ---")
    await bus.publish('market.data', {"tick": True}, sender="Hunter")
    
    await asyncio.sleep(2)
    await bus.stop()
    bus_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())
