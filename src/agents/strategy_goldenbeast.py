import asyncio
from src.core.agent import BaseAgent

class Strategy_GoldenBeast(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m', '1h']
        self.logger.info(f'[GoldenBeast] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), 14)
        self.vars["is_golden"] = await self.ta.crossover(self.get_df(), 9, 21)
        self.vars["is_death"] = await self.ta.crossunder(self.get_df(), 9, 21)
        self.vars["ema_trend"] = await self.ta.ema(self.get_df(), 200)
        self.vars["vol_ma"] = await self.ta.vol_sma(self.get_df(), 20)
        self.vars["current_vol"] = self.get_ohlcv("volume", 0)
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        self.vars["current_price"] = self.get_ohlcv("close", 0)
        if self.vars["my_pos"].size == 0:
            self.vars["cond_trend_buy"] = self.vars["current_price"] > self.vars["ema_trend"]
            self.vars["cond_trend_sell"] = self.vars["current_price"] < self.vars["ema_trend"]
            self.vars["cond_vol"] = self.vars["current_vol"] > self.vars["vol_ma"]
            self.vars["cond_rsi_buy"] = self.vars["rsi_val"] < 70
            self.vars["cond_rsi_sell"] = self.vars["rsi_val"] > 30
            if self.vars["is_golden"] and self.vars["cond_trend_buy"] and self.vars["cond_vol"] and self.vars["cond_rsi_buy"]:
                await self.emit_intent({"action": "BUY", "confidence": 0.95, "basis": "Sniper Buy: All Systems Go"})
            elif self.vars["is_death"] and self.vars["cond_trend_sell"] and self.vars["cond_vol"] and self.vars["cond_rsi_sell"]:
                await self.emit_intent({"action": "SELL", "confidence": 0.95, "basis": "Sniper Sell: All Systems Go"})
            else:
                await self.emit_intent({"action": "WAIT", "basis": "Scanning for High prob setup..."})
        elif self.vars["my_pos"].size > 0:
            if self.vars["is_death"]:
                await self.emit_intent({"action": "EXIT", "confidence": 1.0, "basis": "Trend Reversal (Exit Long)"})
            else:
                await self.emit_intent({"action": "HOLD", "basis": "Riding the Bull"})
        elif self.vars["my_pos"].size < 0:
            if self.vars["is_golden"]:
                await self.emit_intent({"action": "EXIT", "confidence": 1.0, "basis": "Trend Reversal (Exit Short)"})
            else:
                await self.emit_intent({"action": "HOLD", "basis": "Riding the Bear"})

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