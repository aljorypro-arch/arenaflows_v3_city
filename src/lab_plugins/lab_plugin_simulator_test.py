import asyncio
import logging
import os
import sys
from typing import Dict

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.bus import MessageBus, ArenaEvent
from src.simulator.exchange import SovereignExchange

# إعداد السجلات
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)


async def run_forensic(context: Dict) -> Dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    # 1. تشغيل المحاكي برصيد كافٍ للاختبار
    exchange = SovereignExchange("SovereignSim", MessageBus(), initial_balance=50000.0)
    await exchange.run()
    
    # تفريغ قاعدة البيانات لبدء اختبار نظيف
    await exchange.reset(initial_usdt=50000.0)
    
    bus_task = asyncio.create_task(MessageBus().start())
    
    if context.get('mode') == 'FULL_RECONSTRUCTION':
        print("\n--- 1. محاكاة تحديث سعر السوق (BTC = 40,000) ---")
        await MessageBus().publish("market.price_update", {"symbol": "BTC", "price": 40000.0}, sender="DataGuard")
        
        print("\n--- 2. إرسال أمر شراء MARKET لنصف حبة BTC ---")
        await MessageBus().publish("trade.execute_order", {
            "symbol": "BTC", 
            "side": "BUY", 
            "type": "MARKET", 
            "amount": 0.5
        }, sender="ArenaBoss")
        
        print("\n--- 3. إرسال أمر بيع معلق LIMIT بسعر 42,000 لربع حبة BTC ---")
        await MessageBus().publish("trade.execute_order", {
            "symbol": "BTC", 
            "side": "SELL", 
            "type": "LIMIT", 
            "price": 42000.0,
            "amount": 0.25
        }, sender="ArenaBoss")
        
        print("\n--- 4. محاكاة ارتفاع السوق لـ 42,500 لتنفيذ البيع المعلق ---")
        await MessageBus().publish("market.price_update", {"symbol": "BTC", "price": 42500.0}, sender="DataGuard")
    
    # إغلاق
    await MessageBus().stop()
    bus_task.cancel()

    return {'status': 'success', 'message': 'Forensic run completed'}

if __name__ == "__main__":
    asyncio.run(run_forensic(context={}))