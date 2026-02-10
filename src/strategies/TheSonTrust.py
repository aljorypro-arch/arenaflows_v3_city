import asyncio
from src.core.agent import BaseAgent

class Strategy_TheSonTrust(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m']
        self.logger.info(f'[TheSonTrust] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["res"] = await self.ai.ask("Analyze market and provide a verdict.")
        if res.confidence >= 80:
            if res.verdict == "BUY":
                return self._format_verdict({"action": "BUY", "confidence": res.confidence, "basis": "Father's Mandate: " + res.reasoning})
            elif res.verdict == "SELL":
                return self._format_verdict({"action": "SELL", "confidence": res.confidence, "basis": "Father's Mandate: " + res.reasoning})
            else:
                return self._format_verdict({"action": "WAIT", "basis": "Father commands patience"})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "Low confidence"})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }