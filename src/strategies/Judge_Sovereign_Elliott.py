import pandas as pd
import numpy as np
from typing import Any
from scipy.signal import argrelextrema
from src.core.agent import BaseAgent
from src.agents.chronos_v3 import ChronosGate_V3

# --- 🌊 ORIGINAL ELLIOTT MODELS (Preserved) ---
class Wave:
    def __init__(self, number, label, start_price, end_price, swing_type):
        self.number = number
        self.label = label
        self.start_price = start_price
        self.end_price = end_price
        self.swing_type = swing_type
        self.length = abs(end_price - start_price)

class Pattern:
    def __init__(self, pattern_type, trend_direction, confidence, waves):
        self.pattern_type = pattern_type
        self.trend_direction = trend_direction
        self.confidence = confidence
        self.waves = waves

class Judge_Sovereign_Elliott(BaseAgent):
    """
    🌊 Judge Sovereign Elliott (Migrated)
    ------------------------------------
    An Elite judge that uses Fibonacci-validated Elliott Wave theory.
    Direct migration from SovereignCourtCity with Chronos integration.
    """

    async def setup(self) -> None:
        self.chronos = ChronosGate_V3()
        self.lookback = 500

    async def close_case(self, direction: str, confidence: float = 0.0, reason: str = "", symbol: str = "BTCUSDT") -> dict:
        verdict = {
            'direction': direction,
            'confidence': confidence,
            'comment': reason,
            'source': self.name
        }
        return await self.can_i_vote(verdict, symbol)

    async def close_case(self, direction: str, confidence: float = 0.0, reason: str = "", symbol: str = "BTCUSDT") -> dict:
        verdict = {
            'direction': direction,
            'confidence': confidence,
            'comment': reason,
            'source': self.name
        }
        return await self.can_i_vote(verdict, symbol)

    async def get_verdict(self, symbol: str = "BTCUSDT", my_pos: Any = None) -> dict:
        """
        Deliberates the market case using pure Elliott Wave logic.
        Only functions during London and New York sessions.
        """
        
        # 1️⃣ DATA & TIME SYNC
        df = self.get_df()
        if df is None or len(df) < 50:
            return await self.close_case("WAIT", reason="Insufficient data")

        # Use current simulation time from data
        last_ts = df['timestamp'].iloc[-1]
             
        # Convert timestamp to datetime object if needed
        if isinstance(last_ts, (int, float)):
             sim_time = pd.to_datetime(last_ts, unit='ms')
        else:
             sim_time = pd.to_datetime(last_ts)

        # 2️⃣ CHRONOS GATE
        gate_status = self.chronos.check_access(sim_time)
        if gate_status['status'] == "CLOSED":
            return await self.close_case("CHRONOS LOCKED", reason=f"Outside trading hours ({gate_status.get('reason')})")


        # 3️⃣ ANALYSIS (As-Is Logic)
        df_context = df.iloc[-self.lookback:]
        
        # Iterate multiple scales
        for order in [2, 5, 12]:
            swings = self._find_swings(df_context, order=order)
            pattern = self._check_patterns(swings)
            
            if pattern:
                verdict = "LONG" if pattern.trend_direction == "UP" else "SHORT"
                return await self.close_case(
                    verdict,
                    confidence=pattern.confidence,
                    reason=f"{pattern.pattern_type} detected at scale {order}. Fib Score: {pattern.confidence}%"
                )

        return await self.close_case("WAIT", reason="No clear Fib-validated patterns found")

    # --- ⚔️ PROTECTED LOGIC (DO NOT MODIFY) ---

    def _find_swings(self, df, order=5):
        highs = argrelextrema(df['high'].values, np.greater_equal, order=order)[0]
        lows = argrelextrema(df['low'].values, np.less_equal, order=order)[0]
        
        swings = []
        for idx in highs:
            swings.append({'price': df.iloc[idx]['high'], 'type': 'high', 'index': idx})
        for idx in lows:
            swings.append({'price': df.iloc[idx]['low'], 'type': 'low', 'index': idx})
            
        swings_df = pd.DataFrame(swings).sort_values('index').reset_index(drop=True)
        if swings_df.empty: return swings_df
        
        clean = [swings_df.iloc[0]]
        for i in range(1, len(swings_df)):
            curr = swings_df.iloc[i]
            last = clean[-1]
            if curr['type'] != last['type']:
                clean.append(curr)
            else:
                if curr['type'] == 'high' and curr['price'] > last['price']:
                    clean[-1] = curr
                elif curr['type'] == 'low' and curr['price'] < last['price']:
                    clean[-1] = curr
        return pd.DataFrame(clean)

    def _validate_fib(self, w1, w2, w3):
        score = 0
        w2_retrace = w2.length / w1.length if w1.length > 0 else 0
        if w2_retrace <= 0.618: score += 35
        elif w2_retrace <= 0.886: score += 20
        elif w2_retrace <= 1.0: score += 10
            
        w3_ext = w3.length / w1.length if w1.length > 0 else 0
        if w3_ext >= 1.618: score += 45
        elif w3_ext >= 1.0: score += 25
        
        return score

    def _check_patterns(self, swings):
        if len(swings) < 4: return None
        s = swings.iloc[-4:].reset_index(drop=True)
        w1 = Wave(1, '1', s.iloc[0]['price'], s.iloc[1]['price'], s.iloc[0]['type'])
        w2 = Wave(2, '2', s.iloc[1]['price'], s.iloc[2]['price'], s.iloc[1]['type'])
        w3_emerging = Wave(3, '3', s.iloc[2]['price'], s.iloc[3]['price'], s.iloc[2]['type'])
        
        direction = "UP" if w1.swing_type == 'low' else "DOWN"
        fib_score = self._validate_fib(w1, w2, w3_emerging)
        
        if fib_score >= 45: 
             return Pattern("MOMENTUM_W3", direction, fib_score, [w1, w2, w3_emerging])
        return None
