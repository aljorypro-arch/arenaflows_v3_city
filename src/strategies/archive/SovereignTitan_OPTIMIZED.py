import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignTitan_OPTIMIZED(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m', '1h']
        self.logger.info(f'[SovereignTitan_OPTIMIZED] جاهز للمحاكمة (V3 Judge).')
        # self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point"""
        self.vars["ema_fast"] = await self.ta.ema(self.get_df(), 16)
        self.vars["ema_slow"] = await self.ta.ema(self.get_df(), 33)
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), 14)
        self.vars["vol_ma"] = await self.ta.vol_sma(self.get_df(), 20)
        self.vars["current_price"] = self.get_ohlcv("close", 0)
        self.vars["current_vol"] = self.get_ohlcv("volume", 0)
        self.vars["trend_gate"] = await self.ta.ema(self.get_df(), 171)
        self.vars["golden_cross"] = self.vars["ema_fast"] > self.vars["ema_slow"]
        self.vars["death_cross"] = self.vars["ema_fast"] < self.vars["ema_slow"]
        self.vars["is_liquid"] = self.vars["current_vol"] > self.vars["vol_ma"]
        self.vars["is_uptrend"] = self.vars["current_price"] > self.vars["trend_gate"]
        self.vars["is_downtrend"] = self.vars["current_price"] < self.vars["trend_gate"]
        self.vars["rsi_safe_buy"] = self.vars["rsi_val"] < 59
        self.vars["rsi_safe_sell"] = self.vars["rsi_val"] > 29
        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        if self.vars["my_pos"].size == 0:
            if self.vars["golden_cross"] and self.vars["is_uptrend"] and self.vars["is_liquid"] and self.vars["rsi_safe_buy"]:
                return self._format_verdict({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.98, "basis": "Titan Optimized: Genetic Fit Entry"})
            elif self.vars["death_cross"] and self.vars["is_downtrend"] and self.vars["is_liquid"] and self.vars["rsi_safe_sell"]:
                return self._format_verdict({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.98, "basis": "Titan Optimized: Genetic Fit Entry"})
            else:
                return self._format_verdict({"action": "WAIT", "basis": "Titan: Awaiting Liquid Cross"})
        else:
            if (self.vars["my_pos"].size > 0 and self.vars["death_cross"]) or (self.vars["my_pos"].size < 0 and self.vars["golden_cross"]):
                return self._format_verdict({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "Titan: Reverse Signal"})
            else:
                return self._format_verdict({"action": "HOLD", "basis": "Titan: Riding the Trend"})


    def _format_verdict(self, details):
        # Helper to normalize verdict
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }