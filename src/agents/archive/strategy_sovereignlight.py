import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignLight(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m', '1h']
        self.logger.info(f'[SovereignLight] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["symbol"] = "BTCUSDT"
        self.vars["trend_ema"] = await self.ta.ema(self.get_df(), self.get_ohlcv("close", 0), 20)
        self.vars["current_price"] = self.get_ohlcv("close", 0)
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        self.vars["prompt"] = "Price: " + str(self.vars["current_price"]) + ", EMA 20: " + str(self.vars["trend_ema"]) + ". Analysis required."
        self.vars["ai_res"] = await self.ai.ask(self.vars["prompt"])
        self.vars["verdict"] = self.vars["ai_res"].verdict
        self.vars["reasoning"] = self.vars["ai_res"].reasoning
        self.vars["evidence"] = self.vars["ai_res"].evidence
        self.vars["motive"] = "Verdict: " + str(self.vars["verdict"]) + " | Logic: " + str(self.vars["reasoning"]) + " | Proof: " + str(self.vars["evidence"])
        if self.vars["my_pos"].size == 0:
            if self.vars["current_price"] > self.vars["trend_ema"] and self.vars["verdict"] == "BUY":
                await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.85, "basis": self.vars["motive"]})
            elif self.vars["current_price"] < self.vars["trend_ema"] and self.vars["verdict"] == "SELL":
                await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.85, "basis": self.vars["motive"]})
            else:
                await self.emit_intent({"action": "WAIT", "symbol": self.vars["symbol"], "basis": "Standing by: " + str(self.vars["motive"])})
        elif self.vars["my_pos"].size > 0:
            if self.vars["current_price"] < self.vars["trend_ema"] or self.vars["verdict"] == "EXIT" or self.vars["verdict"] == "SELL":
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "Closing Long: " + str(self.vars["motive"])})
            else:
                await self.emit_intent({"action": "HOLD", "symbol": self.vars["symbol"], "basis": "Holding Long: Trend still favors " + str(self.vars["verdict"])})
        elif self.vars["my_pos"].size < 0:
            if self.vars["current_price"] > self.vars["trend_ema"] or self.vars["verdict"] == "EXIT" or self.vars["verdict"] == "BUY":
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "Closing Short: " + str(self.vars["motive"])})
            else:
                await self.emit_intent({"action": "HOLD", "symbol": self.vars["symbol"], "basis": "Holding Short: Trend still favors " + str(self.vars["verdict"])})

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