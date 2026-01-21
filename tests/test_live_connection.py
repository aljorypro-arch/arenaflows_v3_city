"""
سكربت اختبار الاتصال الحي
يتحقق من قدرة BinanceLiveAgent على جلب البيانات
"""
import sys
import os

# إضافة المسار الجذري للمشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import asyncio
import logging
from src.core.bus import MessageBus
from src.agents.binance_live import BinanceLiveAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(message)s')
logger = logging.getLogger("TestLive")

async def test_connection():
    logger.info("🧪 بدء اختبار الاتصال الحي...")
    
    bus = MessageBus()
    # تشغيل الناقل في الخلفية (Task) وليس await مباشر لأنه Loop لا ينتهي
    bus_task = asyncio.create_task(bus.start())
    
    agent = BinanceLiveAgent(
        name="Tester",
        bus=bus,
        symbols=["BTCUSDT"]
    )
    
    # مراقب بسيط للأحداث
    count = 0
    max_events = 5
    
    async def on_market_data(event):
        nonlocal count
        payload = event.payload
        logger.info(f"✅ تم استلام بيانات: {payload['symbol']} السعر: {payload['close']} (Time: {payload['timestamp']})")
        count += 1
    
    bus.subscribe("market.ohlcv", on_market_data)
    
    # تشغيل الوكيل
    logger.info("⏳ جاري تشغيل مهمة الوكيل...")
    task = asyncio.create_task(agent.run())
    logger.info("✅ تم جدولة مهمة الوكيل.")
    
    logger.info("⏳ ننتظر استقبال 5 تحديثات سعرية...")
    
    # ننتظر حتى نستلم 5 رسائل أو تمر 20 ثانية
    start_time = asyncio.get_event_loop().time()
    while count < max_events:
        if asyncio.get_event_loop().time() - start_time > 20:
            logger.error("❌ انتهى الوقت (Timeout) قبل استلام البيانات!")
            break
        await asyncio.sleep(0.5)
        
    logger.info("🛑 إيقاف الاختبار...")
    await bus.stop()
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)
    
    if count >= max_events:
        logger.info("🎉 الاختبار ناجح! الاتصال يعمل.")
    else:
        logger.warning("⚠️ الاختبار غير مكتمل or فشل.")

if __name__ == "__main__":
    asyncio.run(test_connection())
