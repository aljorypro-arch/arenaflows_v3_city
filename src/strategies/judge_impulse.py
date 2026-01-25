from typing import Optional, List
import pandas as pd
import numpy as np
from .fact_protocol import BaseJudge, Fact

class JudgeImpulse(BaseJudge):
    """
    قاضي الدفع (Momentum Measurer).
    يقيس قوة الموجة الحالية مقارنة بالسابق.
    """

    def __init__(self, name: str = "JudgeImpulse", bus: any = None):
        super().__init__(name, bus)
        
    def evaluate(self, data: pd.DataFrame, facts: List[Fact] = []) -> Optional[Fact]:
        if len(data) < 20:
            return None
            
        # We need context of the last swing to define "current wave"
        last_swing_idx = None
        prev_swing_idx = None # For comparing previous wave
        
        # Scan facts backwards
        swings_found = []
        for f in reversed(facts):
            if f.type == "SWING":
                swings_found.append(f)
                if len(swings_found) >= 2:
                    break
        
        if not swings_found:
             return None
             
        # swings_found[0] is latest swing (Start of current potential impulse?)
        # NO. A SWING marks the END of a move (pivot).
        # So the move leading *to* swings_found[0] is the "Latest Completed Wave".
        # The move leading *to* swings_found[1] is the "Previous Wave".
        
        # Wait, if we are live, we might be IN a wave that hasn't formed a swing yet.
        # But JudgeImpulse typically evaluates completed structures or current momentum.
        # The prompt says: "Measures speed... leading to a swing OR break".
        
        # Let's assess the move ending at the LAST CONFIRMED SWING (swings_found[0]).
        # Wave A: starts at swings_found[1].index -> ends at swings_found[0].index
        
        if len(swings_found) < 2:
            return None
            
        latest_swing = swings_found[0] # The one that just happened
        prev_swing = swings_found[1]   # The one before it
        
        # We assume indices are timestamps, need to map to integer rows if possible, 
        # but here we can just use price delta.
        
        price_latest = latest_swing.payload['price']
        price_prev = prev_swing.payload['price']
        
        wave_height = abs(price_latest - price_prev)
        
        # To get "Impulse Ratio", we need a reference. 
        # Maybe the wave before that? (Prev/PrevPrev)
        # Scan one more
        prev_prev_swing = None
        for f in reversed(facts):
            if f.type == "SWING" and f != latest_swing and f != prev_swing:
                 prev_prev_swing = f
                 break
        
        impulse_ratio = 0.0
        if prev_prev_swing:
            price_pp = prev_prev_swing.payload['price']
            prev_wave_height = abs(price_prev - price_pp)
            if prev_wave_height > 0:
                impulse_ratio = wave_height / prev_wave_height
        
        # Other metrics: Momentum (ROC or Slope)
        # Simple ROC of the wave
        # Duration check could be complex with timestamps.
        
        payload = {
            "type": "IMPULSE", # Standard field
            "wave_height": float(wave_height),
            "impulse_ratio": round(float(impulse_ratio), 2),
            "momentum": "strong" if impulse_ratio > 1.0 else "weak"
        }
        
        idx = int(data["timestamp"].iloc[-1]) if "timestamp" in data.columns else int(data.index[-1])
        
        return Fact(
            type="IMPULSE",
            payload=payload,
            confidence=0.8 if impulse_ratio > 0 else 0.5,
            timestamp=idx
        )
