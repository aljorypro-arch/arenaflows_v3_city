# ==============================================================================
# 🌊 SOVEREIGN LAB: SWING WAVES V2 (The V2 Structure Hunter)
# ------------------------------------------------------------------------------
# INHERITANCE: Child of SwingMACD_Sovereign (The Ultimate Edition)
# ARCHITECTURE: V2 (Strict Typed Objects - No more Dict Chaos)
# FEATURES: 
#   1. Impulse/Correction Classification.
#   2. 💀 LOWER THIRD TRAP LOGIC (Inherited from Sovereign).
#   3. Optimized Vectorized Calculation.
# ==============================================================================

from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign, WaveStructure
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np

@dataclass
class WaveStation_v2:
    """
    🏗️ The Atomic Unit of V2 Waves.
    Strictly typed to prevent Judge confusion.
    Maintains compatibility with legacy systems.
    """
    start_index: int
    end_index: int
    start_time: Any
    end_time: Any
    type: str # 'IMPULSE' | 'CORRECTION'
    
    price_start: float
    price_end: float
    price_peak: float # Highest High (Impulse) or Lowest Low (Correction)
    
    histogram_sum: float
    histogram_peak: float
    
    # 💀 TRAP METADATA
    is_trap_candidate: bool = False
    trap_score: float = 0.0 # 0.0 to 1.0 (1.0 = Guaranteed Trap)
    retracement_ratio: float = 0.0
    
    def duration(self) -> int:
        return self.end_index - self.start_index

class SwingWaves_v2(SwingMACD_Sovereign):
    """
    🌊 SwingWaves V2 (The V2 Wave Reader)
    
    MISSION: Provide clean, object-oriented wave data to the Judge_v2.
    UPGRADE: Now powers by the Sovereign Engine (Vectorized).
    """

    def analyze_structure_v2(self, df: pd.DataFrame) -> List[WaveStation_v2]:
        """
        The Main V2 Pipeline.
        Returns a list of WaveStation_v2 objects.
        """
        if df is None or len(df) < 50:
            return []

        # 1️⃣ Ask the Sovereign Engine (v14/Sovereign) for calculations
        # calculate() returns a dict with 'waves' list of WaveStructure objects
        try:
            results = self.calculate(
                df,
                output_format='dataclass',
                include_waves=True,
                include_divergence=False
            )
            
            sovereign_waves: List[WaveStructure] = results.get('waves', [])
            
            # 2️⃣ Adapt to V2 Format (WaveStation_v2) for backward compatibility
            v2_waves: List[WaveStation_v2] = []
            
            for wave in sovereign_waves:
                v2_wave = WaveStation_v2(
                    start_index=wave.start_index,
                    end_index=wave.end_index,
                    start_time=wave.start_time,
                    end_time=wave.end_time,
                    type=wave.wave_type, # Map wave_type -> type
                    price_start=wave.price_start,
                    price_end=wave.price_end,
                    price_peak=wave.price_peak,
                    histogram_sum=wave.histogram_sum,
                    histogram_peak=wave.histogram_peak,
                    is_trap_candidate=wave.is_trap_candidate,
                    trap_score=wave.trap_score,
                    retracement_ratio=wave.retracement_ratio
                )
                v2_waves.append(v2_wave)
                
            return v2_waves

        except Exception as e:
            # Fallback or log error
            print(f"SwingWaves_v2 Error: {e}") # Use print temporarily as logger might not be setup
            return []
        
