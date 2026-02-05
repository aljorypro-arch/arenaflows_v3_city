import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignOracle(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m', '5m', '1h']
        self.logger.info(f'[SovereignOracle] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["ob_bull"] = await self.wave.order_block("BULLISH")
        self.vars["ob_bear"] = await self.wave.order_block("BEARISH")
        self.vars["tr"] = await self.wave.mss()
        if self.vars["tr"] == "BULLISH" and self.get_ohlcv("close", 0) < self.vars["ob_bull"] and self.get_ohlcv("close", 0) > (self.vars["ob_bull"] * 0.998):
            return self._format_verdict({"action": "BUY", "confidence": 0.95, "basis": "Oracle: OB Retest"})
        elif self.vars["tr"] == "BEARISH" and self.get_ohlcv("close", 0) > self.vars["ob_bear"] and self.get_ohlcv("close", 0) < (self.vars["ob_bear"] * 1.002):
            return self._format_verdict({"action": "SELL", "confidence": 0.95, "basis": "Oracle: OB Retest"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Observing..."})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }