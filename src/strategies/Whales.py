import asyncio
from src.core.agent import BaseAgent

class Strategy_Whales(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m', '15m', '1h']
        self.logger.info(f'[Whales] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["bs"] = await self.wave.bias("1h")
        self.vars["wk"] = await self.wave.detect_weakness()
        if self.vars["wk"] == True:
            if self.vars["bs"] == "BEARISH" or self.vars["bs"] == "NEUTRAL":
                return self._format_verdict({"action": "BUY", "confidence": 0.85, "basis": "Whale Reversal: H1 Bearish + 15m Weakness"})
            elif self.vars["bs"] == "BULLISH":
                return self._format_verdict({"action": "SELL", "confidence": 0.85, "basis": "Whale Reversal: H1 Bullish + 15m Weakness"})
            else:
                return self._format_verdict({"action": "WAIT", "basis": "Bias unclear"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Strong trend"})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }