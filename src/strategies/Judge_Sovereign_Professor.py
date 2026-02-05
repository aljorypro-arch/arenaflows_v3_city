from typing import Any
from src.core.agent import BaseAgent
from src.agents.chronos_v3 import ChronosGate_V3
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
import pandas as pd

class Judge_Sovereign_Professor(BaseAgent):
    """
    👨‍🏫 Judge Sovereign Professor (Migrated)
    --------------------------------------
    Translates SwingMACD wisdom into formal judicial votes.
    Focuses on Attack Orders and Trend Continuation.
    """

    async def setup(self) -> None:
        self.chronos = ChronosGate_V3()
        self.engine = SwingMACD_v10()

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
        if len(df) < 30: return await self.close_case("WAIT")

        last_ts = df['timestamp'].iloc[-1]
        sim_time = pd.to_datetime(last_ts)
        
        # 2️⃣ CHRONOS GATE (After Data Sync)
        gate_status = self.chronos.check_access(sim_time)
        if gate_status['status'] == "CLOSED": 
            return await self.close_case("CHRONOS LOCKED")
        
        results = self.engine.calculate(df)
        if not results: return await self.close_case("WAIT")
        
        last_bar = results[-1]
        wisdom = last_bar.get('market_state', {})
        
        intent = wisdom.get('market_intent', 'UNKNOWN')
        trend = wisdom.get('trend', 'UNKNOWN')
        # In the old system, 'attack' was a specific flag. 
        # Here we map it to strong momentum continuation.
        attack = True if (intent == "TREND_CONTINUATION" and wisdom.get('momentum') == "STRONG") else False

        # 3️⃣ ORIGINAL VOTE LOGIC
        if attack:
            verdict = "LONG" if trend == "BULLISH" else "SHORT"
            return await self.close_case(verdict, confidence=100, reason=f"⚔️ ATTACK ORDER (STRONG MOMENTUM)")

        if intent == "TREND_CONTINUATION":
            return await self.close_case(
                "LONG" if trend == "BULLISH" else "SHORT",
                confidence=85,
                reason=f"Trend Continuation confirmed by Professor"
            )

        if intent in ["CORRECTION", "TRANSITION", "RANGE"]:
            return await self.close_case("WAIT", confidence=50, reason=f"Defensive Mode: {intent}")

        return await self.close_case("WAIT")
