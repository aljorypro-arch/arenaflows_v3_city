import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignWaveListener(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m']
        self.logger.info(f'[SovereignWaveListener] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["analysis"] = await self.ta.wave_analysis(self.get_df(), "15m")
        self.vars["bias"] = self.vars["analysis"].get('direction')
        self.vars["wave_count"] = self.vars["analysis"].get('wave')
        self.vars["confidence"] = self.vars["analysis"].get('confidence')
        if self.vars["bias"] == "BULLISH":
            if self.vars["wave_count"] == "3" or self.vars["wave_count"] == "5":
                return self._format_verdict({"action": "BUY", "confidence": 90, "basis": "WaveJudge: Impulse Wave " + str(self.vars["wave_count"])})
            else:
                return self._format_verdict({"action": "BUY", "confidence": 60, "basis": "WaveJudge: Correction Up " + str(self.vars["wave_count"])})
        elif self.vars["bias"] == "BEARISH":
            if self.vars["wave_count"] == "3" or self.vars["wave_count"] == "C":
                return self._format_verdict({"action": "SELL", "confidence": 90, "basis": "WaveJudge: Impulse Down " + str(self.vars["wave_count"])})
            else:
                return self._format_verdict({"action": "SELL", "confidence": 60, "basis": "WaveJudge: Correction Down " + str(self.vars["wave_count"])})
        else:
            return self._format_verdict({"action": "WAIT", "basis": "WaveJudge: Neutral Structure (" + str(self.vars["wave_count"]) + ")"})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }