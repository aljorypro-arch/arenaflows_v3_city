import asyncio
from src.core.agent import BaseAgent

class Strategy_GoldenWarrior(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m', '5m']
        self.logger.info(f'[GoldenWarrior] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["ema_f"] = await self.ta.ema(self.get_df(), self.get_ohlcv("close", 0), 9)
        self.vars["ema_s"] = await self.ta.ema(self.get_df(), self.get_ohlcv("close", 0), 21)
        self.vars["bsline"] = await self.ta.sma(self.get_df(), self.get_ohlcv("close", 0), 50)
        self.vars["rsi_v"] = await self.ta.rsi(self.get_df(), self.get_ohlcv("close", 0), 14)
        self.vars["c_over"] = await self.ta.crossover(self.get_df(), 9, 21)
        self.vars["is_safe"] = self.get_ohlcv("close", 0) > self.vars["bsline"]
        self.vars["rsi_ok"] = self.vars["rsi_v"] < 70
        if self.vars["c_over"] and self.vars["is_safe"] and self.vars["rsi_ok"]:
            return self._format_verdict({"action": "BUY", "confidence": 0.85, "basis": "Golden Cross above SMA50"})
        elif self.vars["rsi_v"] > 75:
            return self._format_verdict({"action": "EXIT", "confidence": 0.90, "basis": "RSI Overheated"})
        elif await self.ta.crossunder(self.get_df(), 9, 21):
            return self._format_verdict({"action": "EXIT", "confidence": 1.0, "basis": "Trend Reversal"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Scanning..."})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }