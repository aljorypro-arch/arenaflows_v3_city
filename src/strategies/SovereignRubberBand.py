import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignRubberBand(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m', '15m']
        self.logger.info(f'[SovereignRubberBand] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["c0"] = self.get_ohlcv("close", 0)
        self.vars["h0"] = self.get_ohlcv("high", 0)
        self.vars["l0"] = self.get_ohlcv("low", 0)
        self.vars["basis"] = await self.ta.sma(self.get_df(), self.get_ohlcv("close", 0), 20)
        self.vars["dev"] = await self.ta.stdev(self.get_df(), self.get_ohlcv("close", 0), 20)
        self.vars["upper"] = str(self.vars["basis"]) + (2 * self.vars["dev"])
        self.vars["lower"] = self.vars["basis"] - (2 * self.vars["dev"])
        self.vars["extension"] = (self.vars["c0"] - self.vars["basis"]) / self.vars["basis"]
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), self.get_ohlcv("close", 0), 14)
        self.vars["is_oversold"] = self.vars["rsi_val"] < 30
        self.vars["is_overbought"] = self.vars["rsi_val"] > 70
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        if self.vars["my_pos"].size == 0:
            if self.vars["l0"] <= self.vars["lower"] and self.vars["is_oversold"]:
                return self._format_verdict({
                    "action": "BUY",
                    "symbol": self.vars["symbol"],
                    "confidence": 0.85,
                    "basis": "Elasticity: Lower Band Touch + RSI Oversold"
                })
            elif self.vars["h0"] >= self.vars["upper"] and self.vars["is_overbought"]:
                return self._format_verdict({
                    "action": "SELL",
                    "symbol": self.vars["symbol"],
                    "confidence": 0.85,
                    "basis": "Elasticity: Upper Band Touch + RSI Overbought"
                })
            else:
                return self._format_verdict({
                    "action": "WAIT",
                    "basis": "Elasticity: Neutral Tension"
                })
        else:
            if self.vars["my_pos"].amount > 0 and self.vars["h0"] >= self.vars["basis"]:
                return self._format_verdict({
                    "action": "EXIT",
                    "symbol": self.vars["symbol"],
                    "confidence": 1.0,
                    "basis": "Elasticity: Mean Reversion Accomplished"
                })
            elif self.vars["my_pos"].amount < 0 and self.vars["l0"] <= self.vars["basis"]:
                return self._format_verdict({
                    "action": "EXIT",
                    "symbol": self.vars["symbol"],
                    "confidence": 1.0,
                    "basis": "Elasticity: Mean Reversion Accomplished"
                })
            else:
                return self._format_verdict({
                    "action": "HOLD",
                    "basis": "Elasticity: Returning to Mean"
                })


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }