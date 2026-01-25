import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignMagnet(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m', '15m']
        self.logger.info(f'[SovereignMagnet] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["pool_high"] = await self.ta.highest(self.get_df(), self.get_ohlcv("high", 0), 20)
        self.vars["pool_low"] = await self.ta.lowest(self.get_df(), self.get_ohlcv("low", 0), 20)
        self.vars["fair_value"] = (str(self.vars["pool_high"]) + str(self.vars["pool_low"])) / 2
        self.vars["c0"] = self.get_ohlcv("close", 0)
        self.vars["l0"] = self.get_ohlcv("low", 0)
        self.vars["h0"] = self.get_ohlcv("high", 0)
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        if self.vars["my_pos"].size == 0:
            if self.vars["l0"] <= self.vars["pool_low"] and self.vars["c0"] > self.vars["pool_low"]:
                return self._format_verdict({
                    "action": "BUY",
                    "symbol": self.vars["symbol"],
                    "confidence": 0.90,
                    "basis": "Magnet: Liquidity Grab at Lows (Spring)"
                })
            elif self.vars["h0"] >= self.vars["pool_high"] and self.vars["c0"] < self.vars["pool_high"]:
                return self._format_verdict({
                    "action": "SELL",
                    "symbol": self.vars["symbol"],
                    "confidence": 0.90,
                    "basis": "Magnet: Liquidity Grab at Highs (Upthrust)"
                })
            else:
                return self._format_verdict({
                    "action": "WAIT",
                    "basis": "Magnet: Hunting Liquidity"
                })
        else:
            if self.vars["my_pos"].amount > 0:
                if self.vars["h0"] >= self.vars["pool_high"]:
                    return self._format_verdict({
                        "action": "EXIT",
                        "symbol": self.vars["symbol"],
                        "confidence": 1.0,
                        "basis": "Magnet: High Liquidity Target Reached"
                    })
                elif self.vars["c0"] < (self.vars["pool_low"] * 0.995):
                    return self._format_verdict({
                        "action": "EXIT",
                        "symbol": self.vars["symbol"],
                        "confidence": 1.0,
                        "basis": "Magnet: Structure Broken (Stop Loss)"
                    })
                else:
                    return self._format_verdict({
                        "action": "HOLD",
                        "basis": "Magnet: Drawn to Highs"
                    })
            elif self.vars["my_pos"].amount < 0:
                if self.vars["l0"] <= self.vars["pool_low"]:
                    return self._format_verdict({
                        "action": "EXIT",
                        "symbol": self.vars["symbol"],
                        "confidence": 1.0,
                        "basis": "Magnet: Low Liquidity Target Reached"
                    })
                elif self.vars["c0"] > (self.vars["pool_high"] * 1.005):
                    return self._format_verdict({
                        "action": "EXIT",
                        "symbol": self.vars["symbol"],
                        "confidence": 1.0,
                        "basis": "Magnet: Structure Broken (Stop Loss)"
                    })
                else:
                    return self._format_verdict({
                        "action": "HOLD",
                        "basis": "Magnet: Drawn to Lows"
                    })


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }