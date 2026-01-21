import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignHunter(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m', '1h']
        self.logger.info(f'[SovereignHunter] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["trend_fast"] = await self.ta.ema(self.get_df(), 50)
        self.vars["trend_slow"] = await self.ta.ema(self.get_df(), 200)
        self.vars["vol_ma"] = await self.ta.vol_sma(self.get_df(), 20)
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), 14)
        self.vars["current_price"] = self.get_ohlcv("close", 0)
        self.vars["current_vol"] = self.get_ohlcv("volume", 0)
        self.vars["is_river_flowing"] = self.vars["trend_fast"] > self.vars["trend_slow"] and self.vars["current_price"] > self.vars["trend_fast"]
        self.vars["is_liquid"] = self.vars["current_vol"] > (self.vars["vol_ma"] * 1.5)
        self.vars["is_momentum_clean"] = self.vars["rsi_val"] > 40 and self.vars["rsi_val"] < 70
        self.vars["ai_res"] = await self.ai.ask("هل ترى فرصة دخول نظيفة مع الاتجاه وتوفر السيولة؟")
        self.vars["verdict"] = self.vars["ai_res"].verdict
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        if self.vars["my_pos"].size == 0:
            if self.vars["is_river_flowing"] and self.vars["is_liquid"] and self.vars["is_momentum_clean"] and self.vars["verdict"] == "BUY":
                await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.98, "basis": "Hunter: Trend + Vol + AI Confirmation"})
            elif self.vars["current_price"] < self.vars["trend_fast"] and self.vars["current_price"] < self.vars["trend_slow"] and self.vars["is_liquid"] and self.vars["verdict"] == "SELL":
                await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.98, "basis": "Hunter: Trend Collapse + Vol + AI Confirmation"})
            else:
                await self.emit_intent({"action": "WAIT", "basis": "Hunter: Stalking the prey..."})
        else:
            if self.vars["verdict"] == "EXIT":
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "Hunter: King Ordered Retreat"})
            else:
                await self.emit_intent({"action": "HOLD", "basis": "Hunter: Riding the wave"})

    async def emit_intent(self, details):
        if 'timestamp' not in details:
            details['timestamp'] = self.ohlcv_data.get('timestamp', ['NOW'])[0]
        await self.emit('court.intent', details)

    async def emit_veto(self, details):
        details['source'] = self.name
        await self.emit('court.veto', details)

    async def emit_testimony(self, details):
        # يمكن استدعاؤها رداً على طلب أو استباقياً
        details['judge_name'] = self.name
        await self.emit('court.testimony', details)