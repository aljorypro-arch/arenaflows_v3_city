import asyncio
from src.core.agent import BaseAgent

class Strategy_WhaleHunter(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m', '1h']
        self.logger.info(f'[WhaleHunter] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["h_bias"] = await self.wave.bias("1h")
        self.vars["ema_50"] = await self.ta.ema(self.get_df(), self.get_ohlcv("close", 0), 50)
        self.vars["rsi_v"] = await self.ta.rsi(self.get_df(), self.get_ohlcv("close", 0), 14)
        self.vars["macd_res"] = await self.ta.macd(self.get_df(), 12, 26, 9)
        self.vars["m_hist"] = self.vars["macd_res"]["hist"]
        self.vars["v_ma"] = await self.ta.vol_sma(self.get_df(), 20)
        self.vars["v_break"] = self.get_ohlcv("volume", 0) > (self.vars["v_ma"] * 1.8)
        self.vars["l_setup"] = (self.vars["h_bias"] != "BEARISH") and (self.get_ohlcv("close", 0) > self.vars["ema_50"]) and (self.vars["m_hist"] > 0) and self.vars["v_break"]
        if self.vars["l_setup"]:
            return self._format_verdict({"action": "BUY", "confidence": 0.88, "basis": "Whale Strike: H1 Bias + Vol Breakout"})
        elif (self.vars["h_bias"] != "BULLISH") and (self.get_ohlcv("close", 0) < self.vars["ema_50"]) and (self.vars["rsi_v"] < 50) and self.vars["v_break"]:
            return self._format_verdict({"action": "SELL", "confidence": 0.82, "basis": "Whale Flush: H1 Bias + Vol Burst"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Listening..."})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0) * 100 if details.get('confidence', 0) < 1 else details.get('confidence', 0),
            'comment': details.get('basis', '')
        }