# ==============================================================================
# 🧬 SWINGMACD FUSION - THE UNIFIED SOVEREIGN ENGINE
# ==============================================================================
# "Speed of the Sovereign, Intelligence of the Wave"
#
# This engine fuses two powerful cores:
# 1. Sovereign Core: Vectorized, fast, trap detection (Trap/Divergence).
# 2. v16 Internal: Elliott Wave, ML Probability, Neural Projection.
#
# It produces a single "Holographic Decision".
# ==============================================================================

import pandas as pd
import numpy as np
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Union
from datetime import datetime

# Import Cores
try:
    from .swingmacd_sovereign import SwingMACD_Sovereign, MarketContext, Divergence
    from .swingmacd_v16 import SwingMACD_v16_Internal
except ImportError:
    # Fallback for local testing
    from swingmacd_sovereign import SwingMACD_Sovereign, MarketContext, Divergence
    from swingmacd_v16 import SwingMACD_v16_Internal

logger = logging.getLogger(__name__)


# ==============================================================================
# 🔮 FUSION DATA STRUCTURES
# ==============================================================================

@dataclass
class FusionDecision:
    """
    The Final Verdict from the Fusion Engine.
    """
    timestamp: datetime
    price: float
    
    # The Unified Signal
    signal: str  # "STRONG_BUY", "BUY", "NEUTRAL", "SELL", "STRONG_SELL", "CAUTION"
    confidence: float  # 0.0 - 100.0
    
    # Supporting Evidence
    primary_trend: str  # From Sovereign
    wave_context: str   # From v16 (e.g., "Wave 3 Developing")
    market_intent: str  # From Sovereign (e.g., "TREND_CONTINUATION")
    
    # Warnings
    warnings: List[str] = field(default_factory=list)  # e.g., ["Bearish Divergence", "Wave 5 End"]
    
    # Targets (if available)
    next_target: Optional[float] = None


# ==============================================================================
# 🧬 FUSION ENGINE CLASS
# ==============================================================================

class SwingMACD_Fusion:
    """
    The Fusion Engine orchestrating Sovereign and v16 cores.
    """
    
    def __init__(self):
        logger.info("⚡ Initializing SwingMACD Fusion Engine...")
        self.sovereign = SwingMACD_Sovereign()
        self.v16 = SwingMACD_v16_Internal()
        logger.info("✅ Fusion Engine Ready")

    def calculate(self, df: pd.DataFrame) -> FusionDecision:
        """
        Execute Fusion Protocol on the provided Dataframe.
        """
        # 1. Execute Sovereign Core (Speed & Traps)
        # We use 'dataclass' format to get the rich MarketContext
        sov_result = self.sovereign.calculate(df, output_format='dataclass', include_divergence=True)
        last_candle_sov = sov_result[-1] if isinstance(sov_result, list) else sov_result['candles'][-1]
        market_ctx: MarketContext = last_candle_sov.get('market_state')
        
        # 2. Execute v16 Internal (Wave & ML)
        v16_df = self.v16.calculate(df)
        last_candle_v16 = v16_df.iloc[-1]
        
        # 3. Synthesize The Verdict
        decision = self._synthesize_verdict(
            price=last_candle_sov['close'],
            timestamp=last_candle_sov['timestamp'],
            sov_ctx=market_ctx,
            sov_divs=sov_result.get('divergences', []) if isinstance(sov_result, dict) else [],
            v16_row=last_candle_v16
        )
        
        return decision

    def _synthesize_verdict(
        self, 
        price: float,
        timestamp: datetime,
        sov_ctx: MarketContext, 
        sov_divs: List[Divergence],
        v16_row: pd.Series
    ) -> FusionDecision:
        """
        The Core Fusion Logic (Consensus Layer).
        """
        signal = "NEUTRAL"
        confidence = 50.0
        warnings_list = []
        
        # Extract Key Metrics
        sov_trend = sov_ctx.trend  # BULLISH / BEARISH
        sov_intent = sov_ctx.market_intent
        
        ew_pattern = str(v16_row.get('ew_pattern', 'Unknown'))
        ew_wave = str(v16_row.get('ew_current_wave', 'Unknown'))
        ew_conf = float(v16_row.get('ew_confidence', 0))
        
        # --- LOGIC GATES ---
        
        # G1: Strong Trend Agreement
        if sov_trend == "BULLISH":
            signal = "BUY" # ⚖️ Default to BUY in bull trend
            confidence = 75
            
            if "Impulse" in ew_pattern:
                if "Wave 3" in ew_wave:
                    signal = "STRONG_BUY"
                    confidence = max(85, ew_conf)
                elif "Wave 5 Developing" in ew_wave:
                    warnings_list.append("Late Stage (Wave 5)")
            
            # 🎯 V17 Sovereign Protocol: Buy the Dip (Pullback in Bull Trend)
            elif "Correction" in ew_pattern or "Wave 4" in ew_wave or "Wave 2" in ew_wave:
                warnings_list.append("Sovereign Buy-The-Dip (Bullish Pullback)")
        
        elif sov_trend == "BEARISH" and "Correction" in ew_pattern:
            if "Wave C Developing" in ew_wave:
                signal = "SELL"
                confidence = 80
        
        # G2: Determine Reversals (Divergence + Wave End)
        has_bearish_div = any(d.divergence_type in ["REGULAR_BEARISH"] for d in sov_divs)
        has_bullish_div = any(d.divergence_type in ["REGULAR_BULLISH"] for d in sov_divs)
        
        if has_bearish_div:
            warnings_list.append("Bearish Divergence Detected")
            # 🎯 V17 Ultimate Gate: Wave 5 Complete + 85%
            if "Wave 5 Complete" in ew_wave and confidence >= 85:
                signal = "STRONG_SELL"
                confidence = 90
                warnings_list.append("Wave 5 Top Confirmed")
            elif signal == "BUY":
                # 🎯 Sovereign Momentum Override: Bypass bearish div in strong bull trend
                # We allow it even in Wave 5 if the trend is strong (The "Last Leg" capture)
                if sov_trend == "BULLISH":
                    warnings_list.append("Sovereign Override: Bypassing Bearish Div in Strong Trend")
                    confidence = 68.5 # ⚖️ ثقة تضمن الدخول فوق حد الـ 68
                else:
                    signal = "CAUTION"
                    confidence = 40
        
        if has_bullish_div:
            warnings_list.append("Bullish Divergence Detected")
            # 🎯 V17 Ultimate Gate: Wave C Complete + 80%
            if ("Correction" in ew_pattern or "Wave C Complete" in ew_wave) and confidence >= 80:
                signal = "STRONG_BUY"
                confidence = 85
                warnings_list.append("Correction End Confirmed")
            elif sov_trend == "BEARISH":
                signal = "EXIT"
                confidence = 75
                warnings_list.append("Exiting Short due to Bullish Divergence")

        # 🎯 V17 Ultimate Gate: Wave 3 + 85% -> HOLD
        if "Wave 3" in ew_wave and confidence >= 85:
            signal = "HOLD"
            warnings_list.append("Strong Impulse (Wave 3) - Holding")

        # 🎯 V17 Ultimate Gate: < 68% Confidence -> WAIT
        if confidence < 68:
            signal = "WAIT"
            warnings_list.append("Insufficient Confidence (<68%)")
        
        # G3: Trap Detection override
        # (Assuming Sovereign handles traps internally, if explicit trap flag exists check it)
        # Here we rely on MarketContext reliability for now.
        if sov_ctx.reliability == "LOW":
            confidence -= 20
            warnings_list.append("Low Reliability Market Context")

        # Extract Targets
        targets = v16_row.get('ew_price_targets')
        next_target = None
        if targets:
            try:
                # Simple parsing assuming list string representation
                t_list = eval(targets)
                if t_list:
                    next_target = t_list[1]  # 1.0 extension common target
            except:
                pass

        return FusionDecision(
            timestamp=timestamp,
            price=price,
            signal=signal,
            confidence=confidence,
            primary_trend=sov_trend,
            wave_context=ew_wave,
            market_intent=sov_intent,
            warnings=warnings_list,
            next_target=next_target
        )
