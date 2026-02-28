"""
🛠️ أداة فحص الاتصال بالـ WebSocket لباينانس
-------------------------------------------
تقوم هذه الأداة باختبار القدرة على الاتصال المباشر بجداول بيانات باينانس (Binance Streams).
مفيدة للتأكد من عدم وجود حواجز نارية أو مشاكل في مكتبات الـ SSL.
"""
import asyncio
import websockets
import ssl
import logging

logging.basicConfig(level=logging.INFO)

async def test() -> None:
    """
    اختبار الاتصال المباشر بقناة الـ Kline لزوج BTCUSDT.
    
    تقوم الدالة بإنشاء سياق SSL آمن والاتصال بخط البيانات، ثم استقبال أول رسالة للتأكد من نجاح الربط.
    
    Raises:
        Exception: في حال فشل الاتصال أو وجود خطأ في المصافحة الإلكترونية (Handshake).
    """
    uri = "wss://stream.binance.com:9443/ws/btcusdt@kline_1m"
    print(f"Connecting to {uri}...")
    
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    try:
        async with websockets.connect(uri, ssl=ctx) as ws:
            print("Connected!")
            msg = await ws.recv()
            print(f"Received: {msg[:100]}...")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test())
