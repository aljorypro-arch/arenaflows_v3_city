import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignTitan(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m', '1h']
        self.logger.info(f'[SovereignTitan] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["ema_fast"] = await self.ta.ema(self.get_df(), 9)
        self.vars["ema_slow"] = await self.ta.ema(self.get_df(), 21)
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), 14)
        self.vars["vol_ma"] = await self.ta.vol_sma(self.get_df(), 20)
        self.vars["current_price"] = self.get_ohlcv("close", 0)
        self.vars["current_vol"] = self.get_ohlcv("volume", 0)
        self.vars["trend_gate"] = await self.ta.ema(self.get_df(), 50)
        self.vars["golden_cross"] = self.vars["ema_fast"] > self.vars["ema_slow"]
        self.vars["death_cross"] = self.vars["ema_fast"] < self.vars["ema_slow"]
        self.vars["is_liquid"] = self.vars["current_vol"] > self.vars["vol_ma"]
        self.vars["is_uptrend"] = self.vars["current_price"] > self.vars["trend_gate"]
        self.vars["is_downtrend"] = self.vars["current_price"] < self.vars["trend_gate"]
        self.vars["rsi_safe_buy"] = self.vars["rsi_val"] < 70
        self.vars["rsi_safe_sell"] = self.vars["rsi_val"] > 30
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        if self.vars["my_pos"].size == 0:
            if self.vars["golden_cross"] and self.vars["is_uptrend"] and self.vars["is_liquid"] and self.vars["rsi_safe_buy"]:
                await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "Titan: Golden Cross + High Liquid + Trend Aligned"})
            elif self.vars["death_cross"] and self.vars["is_downtrend"] and self.vars["is_liquid"] and self.vars["rsi_safe_sell"]:
                await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "Titan: Death Cross + High Liquid + Trend Aligned"})
            else:
                await self.emit_intent({"action": "WAIT", "basis": "Titan: Awaiting Liquid Cross"})
        else:
            if (self.vars["my_pos"].size > 0 and self.vars["death_cross"]) or (self.vars["my_pos"].size < 0 and self.vars["golden_cross"]):
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "Titan: Reverse Signal"})
            else:
                await self.emit_intent({"action": "HOLD", "basis": "Titan: Riding the Trend"})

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