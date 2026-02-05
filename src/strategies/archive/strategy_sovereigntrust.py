import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignTrust(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.logger.info(f'[SovereignTrust] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["ai_res"] = await self.ai.ask("Analyze market structure and provide a verdict.")
        self.vars["verdict"] = self.vars["ai_res"].verdict
        self.vars["confidence"] = self.vars["ai_res"].confidence
        self.vars["reasoning"] = self.vars["ai_res"].reasoning
        
        return self._format_verdict({
            "action": self.vars["verdict"],
            "confidence": self.vars["confidence"],
            "basis": self.vars["reasoning"]
        })


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }