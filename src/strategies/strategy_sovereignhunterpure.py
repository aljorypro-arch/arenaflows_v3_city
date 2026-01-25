import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignHunterPure(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m']
        self.logger.info(f'[SovereignHunterPure] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["ha_c"] = await self.ta.ha_close(self.get_df(), )
        self.vars["ha_o"] = await self.ta.ha_open(self.get_df(), )
        self.vars["is_green"] = self.vars["ha_c"] > self.vars["ha_o"]
        self.vars["is_red"] = self.vars["ha_c"] < self.vars["ha_o"]
        self.vars["current_color"] = "GREEN"
        if self.vars["is_red"]:
            self.vars["current_color"] = "RED"
        if self.vars["is_green"]:
            return self._format_verdict({"action": "BUY", "confidence": 85, "basis": "Zen Hunter: HA Green"})
        elif self.vars["is_red"]:
            return self._format_verdict({"action": "SELL", "confidence": 85, "basis": "Zen Hunter: HA Red"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Zen Hunter: Neutral/Doji"})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }