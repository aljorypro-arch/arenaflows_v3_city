import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignTrust(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m', '5m']
        self.logger.info(f'[SovereignTrust] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        try:
            self.vars["ai_res"] = await self.ai.ask("Analyze market structure and provide a verdict.")
            if not self.vars["ai_res"]:
                return self._format_verdict({"action": "WAIT", "basis": "AI failed to respond"})
                
            self.vars["verdict"] = getattr(self.vars["ai_res"], 'verdict', 'WAIT')
            self.vars["confidence"] = getattr(self.vars["ai_res"], 'confidence', 0)
            self.vars["reasoning"] = getattr(self.vars["ai_res"], 'reasoning', 'No reasoning provided')
            
            if self.vars["verdict"] == "BUY":
                return self._format_verdict({"action": "BUY", "confidence": self.vars["confidence"], "basis": self.vars["reasoning"]})
            elif self.vars["verdict"] == "SELL":
                return self._format_verdict({"action": "SELL", "confidence": self.vars["confidence"], "basis": self.vars["reasoning"]})
            elif self.vars["verdict"] == "EXIT":
                 return self._format_verdict({"action": "EXIT", "confidence": 100.0, "basis": "Sovereign Exit Order: " + str(self.vars["reasoning"])})
            else:
                return self._format_verdict({"action": "WAIT", "basis": "Sovereign Silence: " + str(self.vars["reasoning"])})
        except Exception as e:
            self.logger.error(f"AI Error in SovereignTrust: {e}")
            return self._format_verdict({"action": "WAIT", "basis": f"AI Error: {e}"})


    def _format_verdict(self, details):
        conf = details.get('confidence', 0)
        # Scale to 100 if it looks like 0-1
        if 0 < conf <= 1.0:
            conf = conf * 100
            
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': conf,
            'comment': details.get('basis', '')
        }