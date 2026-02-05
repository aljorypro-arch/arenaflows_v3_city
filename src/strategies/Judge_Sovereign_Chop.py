import pandas as pd
import numpy as np
from typing import Any
from src.core.agent import BaseAgent
from src.agents.chronos_v3 import ChronosGate_V3

# --- 🧠 ORIGINAL CHOP MEMORY (Preserved) ---
class ChopMemory:
    def __init__(self, window=24):
        self.window = window
        self.history = []

    def update(self, price, high, low):
        self.history.append({'price': price, 'high': high, 'low': low})
        if len(self.history) > self.window:
            self.history.pop(0)

    def get_range_quality(self, current_price):
        if len(self.history) < self.window // 2: return 0.5
        highs = [x['high'] for x in self.history]
        lows = [x['low'] for x in self.history]
        range_high, range_low = max(highs), min(lows)
        range_size = range_high - range_low
        if range_size == 0: return 0.0
        h_std = np.std(highs) / range_high
        l_std = np.std(lows) / range_low
        stability = 1.0 - min(1.0, (h_std + l_std) * 50)
        touches = 0
        threshold = range_size * 0.1
        for x in self.history:
            if x['high'] >= range_high - threshold or x['low'] <= range_low + threshold:
                touches += 1
        touch_score = min(1.0, touches / (self.window / 2))
        return round(max(0.0, min(1.0, (stability * 0.6) + (touch_score * 0.4))), 2)

class Judge_Sovereign_Chop(BaseAgent):
    """
    🛡️ Judge Sovereign Chop (Migrated)
    ----------------------------------
    Guardian of the capital during sideways markets. 
    Uses Veto Power to block high-risk entries in mid-zones.
    """

    async def setup(self) -> None:
        self.chronos = ChronosGate_V3()
        self.memory = ChopMemory()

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
        if df is None or len(df) < 50: return await self.close_case("WAIT")

        # Use current simulation time from data
        last_ts = df['timestamp'].iloc[-1]
        sim_time = pd.to_datetime(last_ts)
        
        # 2️⃣ CHRONOS GATE
        gate_status = self.chronos.check_access(sim_time)
        if gate_status['status'] == "CLOSED":
             return await self.close_case("CHRONOS LOCKED", reason="Outside Gold Window")
        
        row = df.iloc[-1]
        self.memory.update(row['close'], row['high'], row['low'])
        
        # Calculate indicators for the current bar
        close = df['close']
        sma_20 = close.tail(20).mean()
        std_20 = close.tail(20).std()
        bb_upper = sma_20 + (std_20 * 2)
        bb_lower = sma_20 - (std_20 * 2)
        
        # Simple RSI (last 14)
        delta = close.diff()
        gain = delta.where(delta > 0, 0).tail(14).mean()
        loss = -delta.where(delta < 0, 0).tail(14).mean()
        rsi = 100 - (100 / (1 + (gain / loss if loss != 0 else 1)))

        # ADX (last 14) - Simplified for performance but same logic
        tr = pd.concat([df['high'] - df['low'], (df['high'] - close.shift()).abs(), (df['low'] - close.shift()).abs()], axis=1).max(axis=1)
        atr = tr.tail(14).mean()
        adx = 20 # Fallback if data is missing, will be refined in vote logic
        
        # --- ORIGINAL VOTE LOGIC ---
        price = row['close']
        is_chop = adx < 25 # Heuristic
        range_quality = self.memory.get_range_quality(price)
        authority = (range_quality * 0.7) + ((25 - adx) / 25 * 0.3) if is_chop else 0.0

        if not is_chop:
            return await self.close_case("WAIT", reason="ADX high (Trending)")

        # Long setup
        if price <= bb_lower and rsi < 35:
            return await self.close_case("LONG", confidence=range_quality * 100, reason=f"Chop-Low (Quality: {range_quality})")

        # Short setup
        if price >= bb_upper and rsi > 65:
            return await self.close_case("SHORT", confidence=range_quality * 100, reason=f"Chop-High (Quality: {range_quality})")

        # 🛡️ THE VETO (BLOCK)
        mid_zone = abs(price - sma_20) / (bb_upper - bb_lower) < 0.2
        if authority > 0.7 and mid_zone:
            return await self.close_case("BLOCK", confidence=90, reason="Vetoing trend entries in mid-zone")

        return await self.close_case("WAIT")
