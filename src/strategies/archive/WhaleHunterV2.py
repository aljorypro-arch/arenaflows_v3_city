import asyncio
from src.core.agent import BaseAgent

class Strategy_WhaleHunterV2(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m', '15m']
        self.logger.info(f'[WhaleHunterV2] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        self.vars["is_active"] = (await self.ask_agent("chronos", "check_access", ))
        self.vars["wave_bias"] = (await self.ask_agent("court", "get_testimony", "WaveJudge")).bias
        self.vars["vol_ma"] = await self.ta.ema(self.get_df(), self.get_ohlcv("volume", 0), 20)
        self.vars["vol_breakout"] = self.get_ohlcv("volume", 0) > (self.vars["vol_ma"] * 1.8)
        if self.vars["my_pos"].size == 0:
            if self.vars["is_active"] and self.vars["vol_breakout"]:
                if self.vars["wave_bias"] == "BULLISH":
                    self.vars["ai_res"] = await self.ai.ask("اختراق حجم شرائي (Whale BUY). هل أؤكد الدخول؟")
                    self.vars["verdict"] = self.vars["ai_res"].verdict
                    self.vars["reasoning"] = self.vars["ai_res"].reasoning
                    self.vars["evidence"] = self.vars["ai_res"].evidence
                    self.vars["motive"] = "Whale Long: " + str(self.vars["reasoning"]) + " | Evidence: " + str(self.vars["evidence"])
                    if self.vars["verdict"] == "BUY" or self.vars["verdict"] == "YES":
                        await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.90, "basis": self.vars["motive"]})
                    else:
                        await self.emit_intent({"action": "WAIT", "basis": "AI rejected Long: " + str(self.vars["reasoning"])})
                elif self.vars["wave_bias"] == "BEARISH":
                    self.vars["ai_res"] = await self.ai.ask("اختراق حجم بيعي (Whale SELL). هل أؤكد الدخول؟")
                    self.vars["verdict"] = self.vars["ai_res"].verdict
                    self.vars["reasoning"] = self.vars["ai_res"].reasoning
                    self.vars["evidence"] = self.vars["ai_res"].evidence
                    self.vars["motive"] = "Whale Short: " + str(self.vars["reasoning"]) + " | Evidence: " + str(self.vars["evidence"])
                    if self.vars["verdict"] == "SELL" or self.vars["verdict"] == "YES":
                        await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.90, "basis": self.vars["motive"]})
                    else:
                        await self.emit_intent({"action": "WAIT", "basis": "AI rejected Short: " + str(self.vars["reasoning"])})
                else:
                    await self.emit_intent({"action": "WAIT", "basis": "Wave Bias Neutral: Standing by"})
            else:
                await self.emit_intent({"action": "WAIT", "basis": "Standing by: No Whale Activity or Gate closed"})
        else:
            if (self.vars["my_pos"].size > 0 and self.vars["wave_bias"] == "BEARISH") or (self.vars["my_pos"].size < 0 and self.vars["wave_bias"] == "BULLISH"):
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "Wave Bias Reversal: Emergency Exit"})
            else:
                self.vars["ai_res"] = await self.ai.ask("نحن في صفقة مفتوحة. هل نستمر (HOLD) أم نخرج (EXIT)؟")
                self.vars["verdict"] = self.vars["ai_res"].verdict
                if self.vars["verdict"] == "EXIT":
                    await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "AI ordered Exit: " + str(self.vars.get("reasoning", "No reason"))})
                else:
                    await self.emit_intent({"action": "HOLD", "basis": "Riding the Whale: AI remains confident"})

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