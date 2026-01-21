import asyncio
import random
from typing import Dict, Any
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class MarketHunter(BaseAgent):
    """
    وكيل رصد السوق (Market Hunter).
    المسؤول عن جلب نبضات السعر والبيانات الفنية من العالم الخارجي.
    """
    def __init__(self, name: str, bus: MessageBus, symbols: list = ["BTCUSDT", "ETHUSDT"]) -> None:
        super().__init__(name, bus)
        self.symbols = symbols
        self.is_hunting = False

    async def setup(self) -> None:
        """تهيئة الرصد والبدء في بث البيانات."""
        self.logger.info(f"بدء عملية الرصد للعملات: {self.symbols}")
        self.is_hunting = True
        self._task = asyncio.create_task(self.start_hunting())

    async def start_hunting(self) -> None:
        """حلقة الرصد المستمرة (بمحاكاة ذكية للبيانات الحقيقية أو ربط API)."""
        base_prices = {"BTCUSDT": 42000.0, "ETHUSDT": 2200.0}
        
        while self.is_hunting:
            for symbol in self.symbols:
                # محاكاة تقلبات السوق الحقيقية
                volatility = base_prices[symbol] * 0.0001
                change = random.uniform(-volatility, volatility)
                base_prices[symbol] += change
                
                price_data = {
                    "symbol": symbol,
                    "price": round(base_prices[symbol], 2),
                    "timestamp": asyncio.get_event_loop().time()
                }

                # حارس جودة البيانات (Data Quality Guard) بسيط
                if price_data["price"] <= 0:
                    self.logger.warning(f"⚠️ رصد قيمة مشبوهة لـ {symbol}: {price_data['price']}")
                    continue

                # ضخ البيانات في الناقل المركزي
                await self.emit("market.price_update", price_data, priority=1)
                
            await asyncio.sleep(1) # سرعة الرصد: نبضة كل ثانية

    async def stop_hunting(self) -> None:
        """إيقاف الرصد بسلام."""
        self.is_hunting = False
        if self._task:
            self._task.cancel()
        self.logger.info("تم تعليق عمليات الرصد.")
