import asyncio
from src.core.agent import BaseAgent

class Strategy_RiseAndShine(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m']
        self.logger.info(f'[RiseAndShine] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["atr_val"] = await self.ta.atr(self.get_df(), 10)
        self.vars["trend_ma"] = await self.ta.ema(self.get_df(), 50)
        self.vars["swing_status"] = await self.ta.swing_macd(self.get_df(), 12, 26, 9)
        self.vars["open_price"] = self.get_ohlcv("open", 0)
        self.vars["close_price"] = self.get_ohlcv("close", 0)
        self.vars["high_price"] = self.get_ohlcv("high", 0)
        self.vars["low_price"] = self.get_ohlcv("low", 0)
        self.vars["ms"] = (self.vars["close_price"] - self.vars["open_price"]) / self.vars["atr_val"]
        self.vars["is_bullish"] = self.vars["ms"] > 0.5
        self.vars["is_bearish"] = self.vars["ms"] < -0.5
        self.vars["pa_bullish"] = (self.vars["close_price"] > self.vars["open_price"]) and ((self.vars["high_price"] - self.vars["close_price"]) < (0.2 * (self.vars["close_price"] - self.vars["open_price"])))
        self.vars["pa_bearish"] = (self.vars["close_price"] < self.vars["open_price"]) and ((self.vars["close_price"] - self.vars["low_price"]) < (0.2 * (self.vars["open_price"] - self.vars["close_price"])))
        self.vars["is_uptrend"] = self.vars["close_price"] > self.vars["trend_ma"]
        self.vars["is_downtrend"] = self.vars["close_price"] < self.vars["trend_ma"]
        self.vars["swing_bullish"] = self.vars["swing_status"] == "GREEN_ZONE"
        self.vars["swing_bearish"] = self.vars["swing_status"] == "RED_ZONE"
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        if self.vars["my_pos"].size == 0:
            if self.vars["is_bullish"] and self.vars["pa_bullish"] and self.vars["is_uptrend"] and self.vars["swing_bullish"]:
                await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "RnS + Gatekeeper + SwingMACD (GREEN)"})
            elif self.vars["is_bearish"] and self.vars["pa_bearish"] and self.vars["is_downtrend"] and self.vars["swing_bearish"]:
                await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "RnS + Gatekeeper + SwingMACD (RED)"})
            else:
                await self.emit_intent({"action": "WAIT", "basis": "RnS: Waiting for Golden Setup"})
        else:
            if (self.vars["my_pos"].size > 0 and self.vars["is_bearish"]) or (self.vars["my_pos"].size < 0 and self.vars["is_bullish"]):
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 0.9, "basis": "RnS: Trend Reversal"})
            else:
                await self.emit_intent({"action": "HOLD", "basis": "RnS: Holding Trend"})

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