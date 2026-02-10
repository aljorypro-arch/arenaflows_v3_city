import asyncio
from src.core.agent import BaseAgent

class Strategy_MockBeast(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1h']
        self.logger.info(f'[MockBeast] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["val"] = await self.ta.rsi(self.get_df(), self.get_ohlcv("close", 0), 14)
        if self.vars["val"] > 50:
            return self._format_verdict(action="BUY", confidence=0.8, basis="Mock Reason")
        else:
            return self._format_verdict(action="SELL", confidence=0.8, basis="Mock Exit")


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }