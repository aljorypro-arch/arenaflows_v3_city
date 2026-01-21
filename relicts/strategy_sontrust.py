import asyncio
from src.core.agent import BaseAgent

class Strategy_SonTrust(BaseAgent):
    def __init__(self, name: str, bus):
        super().__init__(name, bus)
        # هذا الوكيل يفضل فريم 15 دقيقة
        self.required_timeframes = ["15m"]

    async def setup(self):
        self.vars = {}
        self.logger.info(f'[SonTrust] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["symbol"] = "BTCUSDT"
        self.vars["verdict"] = await self.ai.ask("أنا وكيل الابن البار. ماهو قرارك السيادي للـ " + self.vars["symbol"] + " الآن بناءً على النماذج العميقة؟")
        if self.vars["verdict"] == "BUY":
            await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "Pure Obedience to Sovereign AI"})
        elif self.vars["verdict"] == "SELL":
            await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "Pure Obedience to Sovereign AI"})
        else:
            await self.emit_intent({"action": "WAIT", "basis": "Father (AI) is silent or says wait"})

    async def emit_intent(self, details):
        # دمج التوقيت الحالي تلقائياً إذا غاب
        if 'timestamp' not in details:
            details['timestamp'] = self.ohlcv_data.get('timestamp', ['NOW'])[0]
        await self.emit('court.intent', details)