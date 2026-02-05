import asyncio
from src.core.agent import BaseAgent

class Strategy_TheSonTrustV2(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m', '5m']
        self.logger.info(f'[TheSonTrustV2] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        self.vars["ai_res"] = await self.ai.ask("أنا وكيل الابن البار. ماهو قرارك السيادي (BUY/SELL/EXIT/WAIT) للعملة الآن؟")
        self.vars["verdict"] = self.vars["ai_res"].verdict
        self.vars["reasoning"] = self.vars["ai_res"].reasoning
        self.vars["evidence"] = self.vars["ai_res"].evidence
        self.vars["motive"] = "Verdict: " + str(self.vars["verdict"]) + " | Reasoning: " + str(self.vars["reasoning"]) + " | Evidence: " + str(self.vars["evidence"])
        self.vars["has_position"] = self.vars["my_pos"] is not None and self.vars["my_pos"].size != 0
        if not self.vars["has_position"]:
            if self.vars["verdict"] == "BUY":
                await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": self.vars["motive"]})
            elif self.vars["verdict"] == "SELL":
                await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": self.vars["motive"]})
            else:
                await self.emit_intent({"action": "WAIT", "basis": self.vars["motive"]})
        else:
            if self.vars["verdict"] == "EXIT":
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": self.vars["motive"]})
            elif (self.vars["my_pos"].size > 0 and self.vars["verdict"] == "SELL") or (self.vars["my_pos"].size < 0 and self.vars["verdict"] == "BUY"):
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "Reverse/Exit: " + str(self.vars["motive"])})
            else:
                await self.emit_intent({"action": "HOLD", "basis": self.vars["motive"]})

    async def emit_intent(self, details):
        if 'timestamp' not in details:
            timestamps = self.ohlcv_data.get('timestamp', [])
            if timestamps and len(timestamps) > 0:
                details['timestamp'] = timestamps[0]
            else:
                from datetime import datetime
                details['timestamp'] = datetime.now().isoformat()
        await self.emit('court.intent', details)

    async def emit_veto(self, details):
        details['source'] = self.name
        await self.emit('court.veto', details)

    async def emit_testimony(self, details):
        # يمكن استدعاؤها رداً على طلب أو استباقياً
        details['judge_name'] = self.name
        await self.emit('court.testimony', details)