import asyncio
from src.core.agent import BaseAgent

class Strategy_WhalesAggressive(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m', '5m']
        self.logger.info(f'[WhalesAggressive] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["r_v"] = await self.ta.rsi(self.get_df(), 14)
        self.vars["m_l"] = await self.ta.macd_line(self.get_df(), 12, 26, 9)
        if self.vars["r_v"] < 30 and self.vars["m_l"] > -500:
            return self._format_verdict({"action": "BUY", "confidence": 0.65, "basis": "Aggressive Mean Reversion"})
        elif self.vars["r_v"] > 70 and self.vars["m_l"] < 500:
            return self._format_verdict({"action": "SELL", "confidence": 0.65, "basis": "Aggressive Mean Reversion"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Waiting..."})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }