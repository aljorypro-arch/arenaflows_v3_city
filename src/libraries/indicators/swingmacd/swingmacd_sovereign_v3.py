# ==============================================================================
# 👑 SWINGMACD SOVEREIGN V3 - STRUCTURE ENGINE & CHRONO-EFFICIENCY
# ------------------------------------------------------------------------------
# THE SUPREME VERSION:
#   - Structure Derivation Engine (HH/HL/LH/LL)
#   - State Recognition (Flat, ZigZag, Expanded)
#   - The 50% Sovereign Barrier Law
#   - Chrono-Efficiency (The Chord) - Velocity & Time Fatigue
#   - Mother Range Logic
# ==============================================================================

import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Union, Literal
from datetime import datetime
import logging
from enum import Enum
import hashlib
import warnings

warnings.filterwarnings('ignore')

# Setup logging
logger = logging.getLogger(__name__)

# ==============================================================================
# 📊 DATA STRUCTURES (Enhanced for V3)
# ==============================================================================

@dataclass
class SwingPoint:
    """Represents a detected swing with sovereign structural attributes"""
    index: int
    timestamp: Union[pd.Timestamp, datetime, str, int]
    swing_type: str  # "High Swing" | "Low Swing"
    type: str        # "HIGH" | "LOW" (Engine Format)
    price: float
    histogram: float
    
    # 👑 V3 Structural Attributes
    structure: str = "UNKNOWN"      # HH, HL, LH, LL
    velocity: float = 0.0           # The Chord: Price / Time
    wetra: float = 0.0              # 👑 The Grand Secret: Vector Magnitude
    time_delta: int = 0             # Duration since last swing
    time_delta: int = 0             # Duration since last swing
    bar_count: int = 0
    
    # 👑 V3 Logic Flags
    is_50_pct_violation: bool = False
    retest_of_breakdown: bool = False
    is_virtual: bool = False

@dataclass
class WaveStructure:
    """Represents a complete wave with 50% Guard and Efficiency metrics"""
    start_index: int
    end_index: int
    start_time: Union[pd.Timestamp, datetime, str, int]
    end_time: Union[pd.Timestamp, datetime, str, int]
    wave_type: str  # 'IMPULSE' | 'CORRECTION'
    
    price_start: float
    price_end: float
    price_peak: float
    
    histogram_sum: float
    histogram_peak: float
    
    # Retracement Analysis
    retracement_ratio: float = 0.0
    retracement_zone: str = "NONE"
    
    # 👑 V3 Sovereign Metrics
    efficiency: float = 0.0         # Velocity of the wave
    is_50_guard_active: bool = False # Protected by 50% rule?
    state: str = "UNDEFINED"        # From State Recognition

    def duration(self) -> int:
        return self.end_index - self.start_index

@dataclass
class MarketContext:
    """Enhanced market context with State Recognition"""
    trend: str  # "BULLISH" | "BEARISH"
    state: str  # "IMPULSE_UP", "CORRECTION_BALANCED", "RANGE_SNIPING", "EXPANDED_FLAT"
    bias: str   # "CONTINUATION_UP", "REVERSAL_LIKELY", "NEUTRAL"
    confidence: float
    
    # 👑 V3 Signals
    chord_warning: bool = False     # True if efficiency predicts failure
    sovereign_alert: str = ""       # Text alert for the Judge
    version: str = "SOVEREIGN_V3"
    
    # Compatibility
    market_intent: str = "UNDEFINED" # Alias for state/bias combo


# ==============================================================================
# 👑 MAIN CLASS: SwingMACD_Sovereign_V3
# ==============================================================================

class SwingMACD_Sovereign_V3:
    """
    ⚡👑 SwingMACD Sovereign V3 - The Structure Engine
    
    Key Innovations:
    1. Structure Derivation (HH/LL/HL/LH) instead of counting.
    2. State Recognition (ZigZag/Flat/Expanded) from structure chains.
    3. The 50% Barrier: Ignores momentum noise if 50% of range is NOT breached.
    4. Chrono-Efficiency (The Chord): Detects 'Time Fatigue' before price breaks.
    """

    def __init__(
        self,
        fast_length: int = 12,
        slow_length: int = 26,
        signal_length: int = 9,
        swing_sensitivity: float = 0.15,
        min_swing_size: float = 0.5,
        debug: bool = False
    ):
        self.fast_length = fast_length
        self.slow_length = slow_length
        self.signal_length = signal_length
        self.swing_sensitivity = swing_sensitivity
        self.min_swing_size = min_swing_size
        self.debug = debug
        
    def _log(self, message: str, level: str = "INFO"):
        """Sovereign Logging Law: No print(), only logger"""
        if self.debug:
            if level == "INFO": logger.info(message)
            elif level == "WARNING": logger.warning(message)
            elif level == "ERROR": logger.error(message)
            else: logger.debug(message)

    def _calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        close = df['close']
        ema_fast = close.ewm(span=self.fast_length, adjust=False).mean()
        ema_slow = close.ewm(span=self.slow_length, adjust=False).mean()
        df['macd'] = ema_fast - ema_slow
        df['signal'] = df['macd'].ewm(span=self.signal_length, adjust=False).mean()
        df['histogram'] = df['macd'] - df['signal']
        return df

    def _detect_swings_v3(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        V3 Swing Detection:
        Incorporates 'The Chord' (Velocity) during detection to filter weak swings?
        No, detection stays standard, classification happens in extraction.
        """
        df['swing_high'] = False
        df['swing_low'] = False
        hist = df['histogram'].values
        lookback = 3
        
        for i in range(lookback, len(df) - lookback):
            # Swing High
            is_high = all(hist[i] > hist[i-j] for j in range(1, lookback+1))
            is_high = is_high and all(hist[i] > hist[i+j] for j in range(1, lookback+1))
            
            if is_high and abs(hist[i]) > self.min_swing_size:
                df.at[df.index[i], 'swing_high'] = True
            
            # Swing Low
            is_low = all(hist[i] < hist[i-j] for j in range(1, lookback+1))
            is_low = is_low and all(hist[i] < hist[i+j] for j in range(1, lookback+1))
            
            if is_low and abs(hist[i]) > self.min_swing_size:
                df.at[df.index[i], 'swing_low'] = True
        return df

    def _structure_engine(self, swings: List[Dict]) -> List[SwingPoint]:
        """
        👑 THE CORE: Derives HH/HL/LH/LL and calculates Efficiency (The Chord).
        """
        if not swings: return []
        
        structured_swings = []
        last_high = None
        last_low = None
        
        for i, s in enumerate(swings):
            point = SwingPoint(
                index=s['index'],
                timestamp=s['time'],
                swing_type="High Swing" if s['type'] == 'HIGH' else "Low Swing",
                type=s['type'],
                price=s['price_at_swing'],
                histogram=s['hist_at_swing']
            )
            
            # 1. Chrono-Efficiency (The Chord / Al-Wetra)
            if i > 0:
                prev_s = swings[i-1]
                price_delta = abs(point.price - prev_s['price_at_swing'])
                time_delta = point.index - prev_s['index'] # Measured in bars
                point.time_delta = time_delta
                point.bar_count = time_delta
                
                # Velocity = Price / Time
                point.velocity = price_delta / time_delta if time_delta > 0 else 0
                
                # 👑 THE GRAND SECRET: AL-WETRA (The Hypotenuse)
                # Vector Magnitude = sqrt(Time^2 + Price^2)
                # Note: This assumes a 1:1 scaling or raw values.
                # In the original Judge_Sovereign_Math, it was raw dx^2 + dy^2.
                point.wetra = (time_delta**2 + price_delta**2)**0.5
            
            # 2. Structural Labeling (HH/LH/LL/HL)
            if point.type == 'HIGH':
                if last_high is None:
                    point.structure = "H" # Initial
                else:
                    point.structure = "HH" if point.price > last_high else "LH"
                last_high = point.price
                
            elif point.type == 'LOW':
                if last_low is None:
                    point.structure = "L" # Initial
                else:
                    point.structure = "HL" if point.price > last_low else "LL"
                last_low = point.price
                
            structured_swings.append(point)
            
        return structured_swings

    def _derive_market_state(self, swings: List[SwingPoint]) -> MarketContext:
        """
        👑 STATE RECOGNITION: Derives State from the structural chain (last 5).
        """
        if len(swings) < 3:
            return MarketContext("NEUTRAL", "WAITING_DATA", "NEUTRAL", 0.0)
            
        # Get last 5 structures (or fewer if not available)
        chain = [s.structure for s in swings[-5:]]
        last_swing = swings[-1]
        
        # Default
        trend = "BULLISH" if last_swing.type == 'LOW' and last_swing.structure in ['HL', 'L'] else "BEARISH"
        if last_swing.type == 'HIGH' and last_swing.structure == 'HH': trend = "BULLISH"
        
        state = "UNDEFINED"
        bias = "NEUTRAL"
        confidence = 0.5
        sovereign_alert = ""
        
        # 1. State Pattern Matching (The Sovereign Map)
        
        # A. TRENDING STATE (ZigZag)
        # Bull: L -> H -> HL -> HH (Standard Impulse)
        # Or: HH -> HL -> HH (Continuation)
        if (len(chain) >= 3 and chain[-3:] == ['HH', 'HL', 'HH']) or \
           (len(chain) >= 4 and chain[-4:] == ['L', 'H', 'HL', 'HH']):
            state = "ZIGZAG_BULL"
            bias = "CONTINUATION_UP"
            confidence = 0.8
            
        # Bear: H -> L -> LH -> LL (Standard Impulse)
        # Or: LL -> LH -> LL (Continuation)
        elif (len(chain) >= 3 and chain[-3:] == ['LL', 'LH', 'LL']) or \
             (len(chain) >= 4 and chain[-4:] == ['H', 'L', 'LH', 'LL']):
            state = "ZIGZAG_BEAR"
            bias = "CONTINUATION_DOWN"
            confidence = 0.8
            
        # B. COMPLEX STATE (Corrections & Reversals)
        
        # Expanded Flat / Trap: HH -> HL -> HH (Fake) -> LL (Deep)
        elif len(chain) >= 4 and chain[-4:] == ['HH', 'HL', 'HH', 'LL']:
            state = "EXPANDED_FLAT_BEAR"
            bias = "REVERSAL_LIKELY" # Bull Trap
            confidence = 0.8
            sovereign_alert += " | ⚠️ TRAP: Expanded Flat (Bull Trap)"

        elif len(chain) >= 4 and chain[-4:] == ['LL', 'LH', 'LL', 'HH']:
            state = "EXPANDED_FLAT_BULL"
            bias = "REVERSAL_LIKELY" # Bear Trap
            confidence = 0.8
            sovereign_alert += " | ⚠️ TRAP: Expanded Flat (Bear Trap)"

        # Simple Change of Character (Choch)
        elif len(chain) >= 3 and chain[-3:] == ['H', 'HL', 'HH'] and state == "UNDEFINED":
             state = "POSSIBLE_BULL_START"
             bias = "NEUTRAL" # Waiting for HL to confirm
             
        elif len(chain) >= 3 and chain[-3:] == ['L', 'LH', 'LL'] and state == "UNDEFINED":
             state = "POSSIBLE_BEAR_START"
             bias = "NEUTRAL"

        # C. SIDEWAYS / CHAOS
        # If we have alternating non-confirmations e.g. HH -> LL -> LH
        elif chain[-2:] == ['HH', 'LL']:
            state = "EXPANDING_CHAOS" # Megaphone start
            bias = "NEUTRAL"
            confidence = 0.0
            sovereign_alert += " | ⚠️ CHAOS: Megaphone Logic"
        
        # Fallback for Undefined
        if state == "UNDEFINED":
             if trend == "BULLISH": state = "RANGING_BULL"
             else: state = "RANGING_BEAR"
             sovereign_alert += " | ⚠️ UNDEFINED STATE -> FORCED RANGING"

        # D. RANGE / CONSOLIDATION
        
        # Contracting Triangle / Coil: HH -> HL -> LH -> HL
        elif len(chain) >= 4 and chain[-4:] == ['HH', 'HL', 'LH', 'HL']:
            state = "RANGE_CONTRACTING"
            bias = "BREAKOUT_IMMINENT"
            confidence = 0.6
            sovereign_alert += " | ⚠️ COIL: Volatility Squeeze"

        # Flat Range (Bullish context): HH -> HL -> HH (Equal/Lower) -> HL
        # Often appears as HH -> HL -> LH (weak) -> HL
        elif len(chain) >= 4 and chain[-4:] == ['HH', 'HL', 'LH', 'HL']: 
            state = "RANGE_FLAT"
            bias = "NEUTRAL"
            confidence = 0.5
            
        # Standard Flat: H -> L -> H (Equal) -> L (Equal)
        # Representation in structure might be H -> L -> LH -> HL if close? 
        # For now, rely on LH/HL sequences
        elif len(chain) >= 3 and chain[-3:] == ['HL', 'LH', 'HL']:
             state = "RANGE_CHOP"
             bias = "NEUTRAL"
             confidence = 0.4
             sovereign_alert += " | ⚠️ CHOP: No clear trend"

        elif len(chain) >= 3 and chain[-3:] == ['LH', 'HL', 'LH']:
             state = "RANGE_CHOP"
             bias = "NEUTRAL"
             confidence = 0.4
             sovereign_alert += " | ⚠️ CHOP: No clear trend"
            
        # 3. The Chord Check (Efficiency Warning)
        # This checks runs GLOBALLY regardless of pattern state
        chord_warning = False
        if len(swings) >= 2:
            current = swings[-1]
            # Filter swings to get only Highs if current is High, or Lows if current is Low
            same_type_swings = [s for s in swings if s.type == current.type]
            
            if len(same_type_swings) >= 2:
                prev_same = same_type_swings[-2]
                
                # Logic: If we are making a Higher High (Structure = HH)
                # But our Velocity or Wetra is significantly weaker
                if current.structure == 'HH':
                    # Ratio of current velocity to previous velocity
                    velocity_ratio = current.velocity / prev_same.velocity if prev_same.velocity > 0 else 1.0
                    
                    # 👑 Wetra Ratio (The Grand Secret Check)
                    wetra_ratio = current.wetra / prev_same.wetra if prev_same.wetra > 0 else 1.0
                    
                    if velocity_ratio < 0.6: # Threshold: 40% drop in speed
                        chord_warning = True
                        sovereign_alert += f" | ⏳ CHRONO-FATIGUE: HH velocity drop {int((1-velocity_ratio)*100)}%!"
                        
                    if wetra_ratio < 0.8: # Threshold: 20% drop in Vector Magnitude
                        chord_warning = True
                        sovereign_alert += f" | 📐 AL-WETRA WARNING: Vector Shortened {int((1-wetra_ratio)*100)}%!"

        return MarketContext(
            trend=trend,
            state=state,
            bias=bias,
            confidence=confidence,
            chord_warning=chord_warning,
            sovereign_alert=sovereign_alert
        )

    def _check_50_percent_barrier(self, swings: List[SwingPoint]) -> bool:
        """
        👑 THE SECRET 50% RULE:
        Returns TRUE if the 50% barrier of the last major impulse is INTACT (Safe).
        Returns FALSE if violated.
        """
        if len(swings) < 3: return True
        
        # Find Last Major Impulse Range
        # Simplified: Look at the last Swing of opposite type
        current = swings[-1]
        prev = swings[-2]
        
        # Calculate Range of Previous Move
        wave_range = abs(prev.price - swings[-3].price) if len(swings) > 2 else 0
        if wave_range == 0: return True
        
        # Calculate Retracement
        # Current move distance
        current_move = abs(current.price - prev.price)
        retracement_pct = current_move / wave_range
        
        # Rule: If retracement < 0.50, the Barrier is Intact (Trend Strong)
        # If retracement > 0.50, Barrier is Violated (Weakness)
        return retracement_pct < 0.50

    def calculate(self, df: pd.DataFrame, output_format: Literal['dict', 'dataclass'] = 'dict', **kwargs) -> Dict:
        """
        Main Interface
        :param include_waves: Ignored in V3 (Structure Engine), but accepted for compatibility.
        """
        if df is None or df.empty:
            return {'candles': [], 'market_context': None, 'swings': []}

        # 1. Base Calcs
        df = self._calculate_macd(df)
        df = self._detect_swings_v3(df)
        
        # 2. Extract Raw Swings
        raw_swings = []
        for idx, row in df.iterrows():
            if row.get('swing_high', False):
                raw_swings.append({
                    'type': 'HIGH', 'index': df.index.get_loc(idx) if not isinstance(idx, int) else idx,
                    'time': idx, 'price_at_swing': row['close'], 'hist_at_swing': row['histogram']
                })
            elif row.get('swing_low', False):
                raw_swings.append({
                    'type': 'LOW', 'index': df.index.get_loc(idx) if not isinstance(idx, int) else idx,
                    'time': idx, 'price_at_swing': row['close'], 'hist_at_swing': row['histogram']
                })
                
        # 3. 👑 Structure Engine Execution
        structured_swings = self._structure_engine(raw_swings)
        
        # 4. 👑 State Recognition
        context = self._derive_market_state(structured_swings)
        
        # 5. 👑 50% Barrier Check
        is_50_safe = self._check_50_percent_barrier(structured_swings)
        if not is_50_safe:
            context.sovereign_alert += " | 🛡️ 50% BARRIER VIOLATED!"
            
        # Packaging
        # Compatibility: Add 'swing_type' column for Flashback Chart
        df['swing_type'] = None
        df['price_at_swing'] = None
        df['market_state'] = context.state  # 👑 Visualizing the State
        
        df.loc[df['swing_high'], 'swing_type'] = 'High Swing'
        df.loc[df['swing_low'], 'swing_type'] = 'Low Swing'
        
        # Populate price_at_swing for swings
        df.loc[df['swing_high'], 'price_at_swing'] = df['close']
        df.loc[df['swing_low'], 'price_at_swing'] = df['close']
        
        # 👑 Structure Label Injection (NEW)
        df['swing_structure'] = None
        for s in structured_swings:
            # We must map back using the index or timestamp. V3 swings have 'index'.
            # Ensure index is valid for df
            if s.index in df.index:
                df.at[s.index, 'swing_structure'] = s.structure
        
        # Reset Index to preserve Timestamp in to_dict('records')
        df_export = df.reset_index().rename(columns={'index': 'timestamp', 'Date': 'timestamp'})
        # Ensure 'timestamp' column exists (sometimes reset_index names it 'index' or the name of index)
        
        results = df_export.to_dict('records')
        
        final_output = {
            "candles": results,
            "market_context": context,
            "swings": structured_swings,
            "is_50_barrier_safe": is_50_safe
        }
        
        return final_output if output_format == 'dataclass' else results
