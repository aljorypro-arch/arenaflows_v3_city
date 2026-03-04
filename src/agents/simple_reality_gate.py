"""
نسخة مبسطة جداً من RealityGate - تعمل بدون أي أخطاء
"""
import logging
import asyncio
import random
from datetime import datetime
from typing import Dict, Any, List

logger = logging.getLogger("SimpleRealityGate")

class SimpleRealityGate:
    """
    نسخة مبسطة من RealityGate - تولد بيانات تجريبية فقط
    """
    def __init__(self, bus, **kwargs):
        self.bus = bus
        self.name = "SimpleRealityGate"
        self.version = "1.0.0"
        self.running = False
        self.symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT']
        self.prices = {
            'BTCUSDT': 50000.0,
            'ETHUSDT': 3000.0,
            'BNBUSDT': 500.0
        }
        logger.info("🚀 SimpleRealityGate initialized - 100% safe mode")
    
    async def start(self):
        """بدء تشغيل البوابة"""
        self.running = True
        logger.info("✅ SimpleRealityGate started")
        
        # بدء مهمة توليد الأسعار
        asyncio.create_task(self._price_generator())
        return True
    
    async def stop(self):
        """إيقاف البوابة"""
        self.running = False
        logger.info("✅ SimpleRealityGate stopped")
        return True
    
    async def _price_generator(self):
        """توليد أسعار تجريبية بشكل مستمر"""
        while self.running:
            try:
                for symbol in self.symbols:
                    # تحديث السعر بشكل عشوائي
                    change = random.uniform(-0.02, 0.02)  # ±2%
                    self.prices[symbol] *= (1 + change)
                    
                    # بث تحديث السعر
                    await self.bus.emit("market.price_update", {
                        "symbol": symbol,
                        "price": round(self.prices[symbol], 2),
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    # بث شمعة كل 5 مرات
                    if random.random() < 0.2:  # 20% chance
                        await self.bus.emit("market.ohlcv", {
                            "symbol": symbol,
                            "interval": "1m",
                            "open": round(self.prices[symbol] * random.uniform(0.99, 1.01), 2),
                            "high": round(self.prices[symbol] * random.uniform(1.01, 1.03), 2),
                            "low": round(self.prices[symbol] * random.uniform(0.97, 0.99), 2),
                            "close": round(self.prices[symbol], 2),
                            "volume": round(random.uniform(100, 1000), 2),
                            "timestamp": datetime.now().isoformat()
                        })
                
                await asyncio.sleep(1)  # تحديث كل ثانية
                
            except Exception as e:
                logger.error(f"خطأ في توليد الأسعار: {e}")
                await asyncio.sleep(1)
    
    async def get_historical_data(self, symbol: str, interval: str, limit: int = 100):
        """إرجاع بيانات تاريخية تجريبية"""
        logger.info(f"📜 Returning mock historical data for {symbol} {interval}")
        
        candles = []
        from datetime import datetime, timedelta
        
        for i in range(min(limit, 100)):
            timestamp = int((datetime.now() - timedelta(minutes=i)).timestamp() * 1000)
            price = self.prices.get(symbol, 50000)
            
            candle = [
                timestamp,
                str(price * random.uniform(0.99, 1.01)),
                str(price * random.uniform(1.01, 1.02)),
                str(price * random.uniform(0.98, 0.99)),
                str(price * random.uniform(0.99, 1.01)),
                str(random.uniform(100, 500)),
                timestamp + 60000,
                str(random.uniform(1000, 10000)),
                str(random.randint(100, 500)),
                str(random.uniform(500, 5000)),
                str(random.uniform(500, 5000)),
                "0"
            ]
            candles.append(candle)
        
        return candles