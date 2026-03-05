import asyncio
from src.core.agent import BaseAgent

class Strategy_WhaleHunter(BaseAgent):
    def __init__(self, name: str, bus):
        super().__init__(name, bus)
        # هذا الوكيل يفضل فريم 5 دقائق للصيد
        self.required_timeframes = ["5m"]

    async def setup(self):
        self.vars = {}
        self.logger.info(f'[WhaleHunter] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["symbol"] = "BTCUSDT"
        self.vars["is_active"] = await self.ask_agent("chronos", "is_gold_window", )
        self.vars["wave_bias"] = await self.ask_agent("court", "get_testimony", "WaveJudge").bias
        self.vars["vol_ma"] = await self.ta.ema(self.get_ohlcv("volume", 0), 20)
        self.vars["vol_breakout"] = self.get_ohlcv("volume", 0) > (self.vars["vol_ma"] * 1.8)
        if self.vars["is_active"] and self.vars["wave_bias"] == "BULLISH" and self.vars["vol_breakout"]:
            self.vars["ai_approval"] = await self.ai.ask("رصدت اختراق حجم (Whale) مع اتجاه صاعد. هل أؤكد الدخول؟")
            if self.vars["ai_approval"] == "YES":
                await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.90, "basis": "Whale Hunter V2: Chronos + Wave Resonace + Vol Breakout"})
            else:
                await self.emit_intent({"action": "HOLD", "basis": "AI cautioned against the move"})
        else:
            await self.emit_intent({"action": "WAIT", "basis": "Waiting for Gold Window or Wave Alignment"})

    async def emit_intent(self, details):
        # دمج التوقيت الحالي تلقائياً إذا غاب
        if 'timestamp' not in details:
            details['timestamp'] = self.ohlcv_data.get('timestamp', ['NOW'])[0]
        await self.emit('court.intent', details)