import pandas as pd
from typing import Any
from src.core.agent import BaseAgent
from src.agents.chronos_v3 import ChronosGate_V3

class Judge_Sovereign_Trend(BaseAgent):
    """
    👑 Judge Sovereign Trend (Migrated)
    ----------------------------------
    Checks the general health of the market using EMA 200 + MACD.
    The "Imperial Border" logic.
    """

    async def setup(self) -> None:
        self.chronos = ChronosGate_V3()

    async def close_case(self, direction: str, confidence: float = 0.0, reason: str = "", symbol: str = "BTCUSDT") -> dict:
        verdict = {
            'direction': direction,
            'confidence': confidence,
            'comment': reason,
            'source': self.name
        }
        return await self.can_i_vote(verdict, symbol)

    async def get_verdict(self, symbol: str = "BTCUSDT", my_pos: Any = None) -> dict:
        # 1️⃣ DATA & TIME
        df = self.get_df()
        if df is None or len(df) < 200: return await self.close_case("WAIT", reason="Warming up EMA 200")

        last_ts = df['timestamp'].iloc[-1]
        sim_time = pd.to_datetime(last_ts)
        
        # 2️⃣ CHRONOS GATE
        gate_status = self.chronos.check_access(sim_time)
        if gate_status['status'] == "CLOSED":
             return await self.close_case("CHRONOS LOCKED")
        
        close_series = df['close']
        ema_200 = close_series.ewm(span=200, adjust=False).mean().iloc[-1]
        
        # MACD
        exp1 = close_series.ewm(span=12, adjust=False).mean()
        exp2 = close_series.ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()
        
        curr_price = close_series.iloc[-1]
        curr_macd = macd.iloc[-1]
        curr_sig = signal.iloc[-1]
        curr_hist = curr_macd - curr_sig

        # 3️⃣ ORIGINAL VOTE LOGIC
        overall_trend = "BULLISH" if curr_price > ema_200 else "BEARISH"
        macd_bullish = (curr_macd > curr_sig) and (curr_hist > 0)
        macd_bearish = (curr_macd < curr_sig) and (curr_hist < 0)

        if overall_trend == "BULLISH":
            if macd_bullish:
                return await self.close_case("LONG", confidence=90, reason="Above EMA200 + MACD Bullish")
            else:
                return await self.close_case("WAIT", confidence=50, reason="Above EMA200 but MACD weak")
                
        elif overall_trend == "BEARISH":
            if macd_bearish:
                return await self.close_case("SHORT", confidence=90, reason="Below EMA200 + MACD Bearish")
            else:
                return await self.close_case("WAIT", confidence=50, reason="Below EMA200 but MACD weak")

        return await self.close_case("WAIT")
