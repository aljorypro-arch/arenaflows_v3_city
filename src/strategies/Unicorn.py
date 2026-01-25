import asyncio
from src.core.agent import BaseAgent

class Strategy_Unicorn(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m', '1h']
        self.logger.info(f'[Unicorn] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["tr"] = await self.wave.mss()
        self.vars["bs"] = await self.wave.bias("1h")
        self.vars["f_bull"] = await self.wave.fvg("BULLISH")
        self.vars["f_bear"] = await self.wave.fvg("BEARISH")
        if self.vars["tr"] == "BULLISH" and self.vars["bs"] == "BULLISH" and self.vars["f_bull"] > 0:
            return self._format_verdict({"action": "BUY", "confidence": 0.90, "basis": "Unicorn Setup: MSS + FVG inside Bullish Bias"})
        elif self.vars["tr"] == "BEARISH" and self.vars["bs"] == "BEARISH" and self.vars["f_bear"] > 0:
            return self._format_verdict({"action": "SELL", "confidence": 0.90, "basis": "Unicorn Setup: Bearish Flow"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Searching..."})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }