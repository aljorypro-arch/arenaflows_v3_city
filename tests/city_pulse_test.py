import asyncio
import logging
import sys
from src.core.bus import MessageBus
from src.agents.market_hunter import MarketHunter
from src.agents.conan import ConanAgent
from src.court.kernel import CourtKernel
from src.simulator.exchange import SovereignExchange

# إعداد السجلات الملكية
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)

async def main():
    # 1. تهيئة النواة
    bus = MessageBus()
    
    # 2. استدعاء أعضاء الحكومة السيادية
    hunter = MarketHunter("Hunter-01", bus)
    conan = ConanAgent("Conan-2.0", bus)
    court = CourtKernel("HighCourt", bus)
    exchange = SovereignExchange("SovereignSim", bus)
    
    # 3. تفعيل الوكلاء
    await hunter.run()
    await conan.run()
    await court.run()
    await exchange.run()
    
    # 4. تشغيل قلب النظام
    bus_task = asyncio.create_task(bus.start())
    
    print("\n" + "="*50)
    print("🏰 مدينة ArenaFlows V2 تنبض بالحياة الآن 🏰")
    print("="*50 + "\n")
    
    # محاكاة دورة حياة لمدة 5 ثوانٍ
    # سترى في السجلات:
    # - Hunter يضخ الأسعار
    # - Conan يراقب
    # - Exchange يتلقى الأسعار
    
    await asyncio.sleep(5)
    
    print("\n--- 🚨 محاكاة قرار سيادي بتجميد التعديل ---")
    await bus.publish("sovereign.decree", {"type": "FREEZE"}, sender="SovereignUser")
    
    await asyncio.sleep(2)
    
    # إغلاق المدينة بسلام
    await hunter.stop_hunting()
    await bus.stop()
    bus_task.cancel()
    print("\n--- تم حفظ استقرار المدينة والانسحاب بسلام ---")

if __name__ == "__main__":
    asyncio.run(main())
