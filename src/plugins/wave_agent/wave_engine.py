
from src.domain.analysis.indicators.wave_core import MacdWaveCore, WaveSwing
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class WaveCounterAdapter:
    """
    🌊 Adapter: Connects the old 'WaveCounter' interface to the new 'MacdWaveCore'.
    """
    def __init__(self):
        self.core = MacdWaveCore()

    def count(self, df: pd.DataFrame, timeframe: str) -> dict:
        """
        Runs the MacdWaveCore on the dataframe and returns a formatted dict.
        """
        if df.empty:
            return {"wave": "UNKNOWN", "phase": "WAITING", "confidence": "LOW", "direction": "NEUTRAL"}
        
        # 1. Feed Core (Simulate Stream or Batch Update)
        # For batch analysis, we iterate the last portion to build state if needed,
        # or assuming the core can handle a bulk update if we modify it.
        # Check wave_core.py update() method - it takes full DF and looks at last candle.
        # To identify swings, we need to iterate history.
        
        # Reset core for fresh analysis of this DF ( Stateless for this call)
        self.core = MacdWaveCore() 
        
        # Optimization: Analyze last 300 bars
        start_idx = max(0, len(df) - 300)
        
        # Iterate to build swings
        # TODO: Optimize this in future. Loop overhead in Python is high.
        swings_found = []
        for i in range(start_idx, len(df)):
            sub_df = df.iloc[0:i+1] # This slicing is slow O(N^2). 
            # Ideally MacdWaveCore should accept an index pointer on the main DF.
            # But for now, we do what works to restore TRUTH.
            
            # FASTER APPROACH: Just pass the full DF but tell core which index to look at?
            # Core uses .iloc[-1]. 
            
            s = self.core.update(sub_df)
            if s: swings_found.append(s)
            
        # 2. Analyze Swings
        last_swing = self.core.last_sealed_swing
        regime = self.core.current_regime
        
        # 3. Determine Wave Count (Simplified logic for now)
        # If Green Regime + Last Swing was Low -> We are in Impulse Up?
        # If Red Regime + Last Swing was Low -> We are moving down from High.
        
        wave_label = "0"
        phase = "WAITING"
        direction = "NEUTRAL"
        
        if regime == "GREEN":
            direction = "BULLISH"
            phase = "IMPULSE_BULLISH" if (last_swing and last_swing.type == "LOW") else "CORRECTION_UP"
            wave_label = "3" # Placeholder for Impulse
        else: # RED
            direction = "BEARISH"
            phase = "IMPULSE_BEARISH" if (last_swing and last_swing.type == "HIGH") else "CORRECTION_DOWN"
            wave_label = "C" # Placeholder for Correction
            
        # Refine with Swing Count
        if len(swings_found) > 2:
            # simple count
            wave_label = str(len(swings_found) % 5 + 1)
            
        return {
            "wave": wave_label,
            "phase": phase,
            "confidence": "HIGH" if len(swings_found) > 5 else "MEDIUM",
            "direction": direction,
            "swings_found": len(swings_found)
        }

class UnifiedDecisionEngine:
    """
    💎 The Real Engine (Powered by MacdWaveCore)
    """
    def __init__(self, timeframe="M15"):
        self.timeframe = timeframe
        self.wave_counter = WaveCounterAdapter()
        class MockEvaluator: 
            def summary(self, tf): return {"stability": 0.9, "noise_ratio": 0.1}
        self.evaluator = MockEvaluator()
        
    def step(self, df: pd.DataFrame) -> dict:
        wc = self.wave_counter.count(df, self.timeframe)
        bias = wc['direction']
        
        decision = "WAIT"
        if bias == "BULLISH" and wc['wave'] in ["3", "5"]:
            decision = "ALLOW"
        elif bias == "BEARISH":
            decision = "BLOCK"
            
        return {
            "decision": decision,
            "bias": bias,
            "risk": "MEDIUM",
            "reason_code": f"REAL_CORE_{wc['wave']}"
        }
