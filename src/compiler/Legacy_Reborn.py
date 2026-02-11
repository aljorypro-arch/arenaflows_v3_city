import asyncio
from src.core.agent import BaseAgent

class Strategy_Legacy_Reborn(BaseAgent):
    """
    ArenaScript V8 Strategy: Legacy_Reborn
    Generated with V8 Transpiler (Phases 3)
    """
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m']
        self.logger.info(f'[Legacy_Reborn] ✅ جاهز (V8 Enhanced)')

    def is_valid(self, val):
        """Generated from ArenaScript function"""
        return val > threshold

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point (Enhanced V8)"""
        self.vars["threshold"] = 50 // Constant folding should optimize this to 50
        self.vars["rsi_period"] = 14
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), close, self.vars["rsi_period"])
        self.vars["periods"] = [10, 20, 50]
        self.vars["count"] = 0
        # ArenaScript Loop
        for p in self.vars["periods"]:
                self.vars['p'] = p
            self.vars["ema_val"] = await self.ta.ema(self.get_df(), close, p)
            if close > self.vars["ema_val"]:
                self.vars["count"] = count + 1
        self.vars["trend_status"] = "NEUTRAL"
        match self.vars["count"]:
                case 3:
                self.vars["trend_status"] = "STRONG_BULL"
                case 2:
                self.vars["trend_status"] = "WEAK_BULL"
                case 0:
                self.vars["trend_status"] = "BEARISH"
                case _ if rsi_val > 70:
                self.vars["trend_status"] = "OVERBOUGHT"
                case _:
                self.vars["trend_status"] = "SIDEWAYS"
        self.vars["signal"] = "WAIT"
        # Batched 2 async calls for performance
        self.vars["ema_fast"], self.vars["ema_slow"] = await asyncio.gather(self.ta.ema(self.get_df(), close, 9), self.ta.ema(self.get_df(), close, 21))
        if self.vars["ema_fast"] > self.vars["ema_slow"]:
            self.vars["signal"] = "BUY"
        else:
            self.vars["signal"] = "SELL"
        self.vars["valid"] = self.math_lib.is_valid(self.vars["count"])
        if self.vars["valid"]:
                return self._format_verdict({"action": signal, "trend": trend_status})
        else:
                return self._format_verdict({"action": "WAIT", "reason": "Math check failed"})

    def _format_verdict(self, details):
        """Helper to normalize verdict"""
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }