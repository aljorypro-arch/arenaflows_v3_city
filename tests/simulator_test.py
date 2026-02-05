import asyncio
import logging
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))
from src.core.bus import MessageBus, ArenaEvent
from src.simulator.exchange import SovereignExchange

# إعداد السجلات
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)

async def main():
    bus = MessageBus()
    
    # 1. تشغيل المحاكي برصيد كافٍ للاختبار
    exchange = SovereignExchange("SovereignSim", bus, initial_balance=50000.0)
    await exchange.run()
    
    # تفريغ قاعدة البيانات لبدء اختبار نظيف
    await exchange.reset(initial_usdt=50000.0)
    
    bus_task = asyncio.create_task(bus.start())
    
    print("\n--- 1. محاكاة تحديث سعر السوق (BTC = 40,000) ---")
    await bus.publish("market.price_update", {"symbol": "BTC", "price": 40000.0}, sender="DataGuard")
    
    print("\n--- 2. إرسال أمر شراء MARKET لنصف حبة BTC ---")
    await bus.publish("trade.execute_order", {
        "symbol": "BTC", 
        "side": "BUY", 
        "type": "MARKET", 
        "amount": 0.5
    }, sender="ArenaBoss")
    
    await asyncio.sleep(0.5)
    
    print("\n--- 3. إرسال أمر بيع معلق LIMIT بسعر 42,000 لربع حبة BTC ---")
    await bus.publish("trade.execute_order", {
        "symbol": "BTC", 
        "side": "SELL", 
        "type": "LIMIT", 
        "price": 42000.0,
        "amount": 0.25
    }, sender="ArenaBoss")
    
    await asyncio.sleep(0.5)
    
    print("\n--- 4. محاكاة ارتفاع السوق لـ 42,500 لتنفيذ البيع المعلق ---")
    await bus.publish("market.price_update", {"symbol": "BTC", "price": 42500.0}, sender="DataGuard")
    
    await asyncio.sleep(1)
    
    # إغلاق
    await bus.stop()
    bus_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())
