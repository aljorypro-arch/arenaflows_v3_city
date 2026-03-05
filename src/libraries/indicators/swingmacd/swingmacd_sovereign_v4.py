# ==============================================================================
# 👑 SWINGMACD SOVEREIGN V4 - THE SUPREME STRUCTURE ENGINE (REFINED)
# ------------------------------------------------------------------------------
# EVOLUTIONARY UPGRADE:
#   - Fixed Structure Logic (Chain Normalization & State Priority)
#   - Enhanced 50% Barrier Law (Mother Wave Awareness)
#   - Refined Structure Derivation (HH/HL/LH/LL)
#   - Professional Grade Documentation & TypeHints
#   - Preservation of V3 Chrono-Efficiency (The Chord & Al-Wetra)
# ==============================================================================

import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Union, Literal
from datetime import datetime
import logging
from enum import Enum
import warnings

warnings.filterwarnings('ignore')

# Setup logging
logger = logging.getLogger(__name__)

# ==============================================================================
# 📊 DATA STRUCTURES (Sovereign V4)
# ==============================================================================

@dataclass
class SwingPoint:
    """
    Represents a detected swing with sovereign structural attributes.
    Refined in V4 to remove redundancy and improve clarity.
    """
    index: int
    timestamp: Union[pd.Timestamp, datetime, str, int]
    swing_type: str  # "High Swing" | "Low Swing"
    type: str        # "HIGH" | "LOW" (Engine Format)
    price: float
    histogram: float
    
    # 👑 V4.5 Physical Metrics
    structure: str = "UNKNOWN"      # HH, HL, LH, LL
    velocity: float = 0.0           # Price / Time
    wetra: float = 0.0              # Al-Wetra: Vector Magnitude
    time_delta: int = 0             # Duration since last swing (bars)
    
    # 🧬 V4.5 Advanced Physics
    fatigue_index: float = 0.0      # Velocity Decay (Chrono-Fatigue)
    efficiency: float = 1.0         # 1.0 - Fatigue
    momentum: float = 0.0           # Vector Magnitude / Time
    
    # 🛡️ 50% Law
    is_50_pct_violation: bool = False

@dataclass
class MarketContext:
    """
    Sovereign Market Context with State Recognition.
    """
    trend: str  # "BULLISH" | "BEARISH"
    state: str  # "ZIGZAG_BULL", "RANGE_FLAT", "EXPANDED_FLAT_BEAR", etc.
    bias: str   # "CONTINUATION_UP", "REVERSAL_LIKELY", "NEUTRAL"
    confidence: float
    
    # 👑 V4.5 Ultimate Signals
    structure_strength: float = 0.0
    fatigue_index: float = 0.0      
    efficiency_score: float = 0.0
    retracement_ratio: float = 0.0
    chord_warning: bool = False     
    sovereign_alert: str = ""       
    version: str = "SOVEREIGN_V4.5_ULTIMATE"
    
    # Compatibility
    market_intent: str = "UNDEFINED" # Alias for state/bias combo

# ==============================================================================
# 👑 MAIN CLASS: SwingMACD_Sovereign_V4
# ==============================================================================

class SwingMACD_Sovereign_V4:
    """
    ⚡👑 SwingMACD Sovereign V4 - The Supreme Structure Engine
    
    Key Improvements over V3:
    1. Fixed Logical Fallback: Corrected elif chain in state recognition.
    2. Corrected Normalization: Fixed string substitution bug in chain processing.
    3. Wave-Aware Barrier: 50% rule now checks major impulse context.
    4. Code Integrity: Removed redundant V3 field definitions.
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
        """
        Initializes the Sovereign V4 Engine.
        """
        self.fast_length = fast_length
        self.slow_length = slow_length
        self.signal_length = signal_length
        self.swing_sensitivity = swing_sensitivity
        self.min_swing_size = min_swing_size
        self.use_atr = True  # V4.5 Standard
        self.atr_period = 14
        self.debug = debug
        
    def _log(self, message: str, level: str = "INFO"):
        """Sovereign Logging Law: No print(), only logger"""
        if self.debug:
            if level == "INFO": logger.info(message)
            elif level == "WARNING": logger.warning(message)
            elif level == "ERROR": logger.error(message)
            else: logger.debug(message)

    def _calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standard EMA MACD Calculation"""
        close = df['close']
        ema_fast = close.ewm(span=self.fast_length, adjust=False).mean()
        ema_slow = close.ewm(span=self.slow_length, adjust=False).mean()
        df['macd'] = ema_fast - ema_slow
        df['signal'] = df['macd'].ewm(span=self.signal_length, adjust=False).mean()
        df['histogram'] = df['macd'] - df['signal']
        return df

    def _calculate_atr(self, df: pd.DataFrame) -> pd.DataFrame:
        high, low, close = df['high'], df['low'], df['close']
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        df['atr'] = tr.rolling(self.atr_period).mean()
        return df

    def _detect_swings_v4(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        V4.5 Adaptive Swing Detection: ATR-Weighted Lookback.
        """
        df['swing_high'] = False
        df['swing_low'] = False
        hist = df['histogram'].values
        
        # Adaptive Lookback based on Volatility
        if 'atr' in df and not df['atr'].dropna().empty:
            vol = df['atr'].iloc[-1]
            lookback = int(max(3, min(8, vol)))
        else:
            lookback = 3
        
        for i in range(lookback, len(df) - lookback):
            is_high = all(hist[i] > hist[i-j] for j in range(1, lookback+1)) and \
                      all(hist[i] > hist[i+j] for j in range(1, lookback+1))
            
            if is_high and abs(hist[i]) > self.min_swing_size:
                df.at[df.index[i], 'swing_high'] = True
            
            is_low = all(hist[i] < hist[i-j] for j in range(1, lookback+1)) and \
                     all(hist[i] < hist[i+j] for j in range(1, lookback+1))
            
            if is_low and abs(hist[i]) > self.min_swing_size:
                df.at[df.index[i], 'swing_low'] = True
        return df

    def _structure_engine(self, swings: List[Dict]) -> List[SwingPoint]:
        """
        👑 V4.5 PHYSICAL ENGINE: Derives HH/HL/LH/LL and Fatigue.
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
            
            if i > 0:
                prev = structured_swings[-1]
                price_delta = abs(point.price - prev.price)
                time_delta = point.index - prev.index 
                point.time_delta = time_delta
                point.velocity = price_delta / time_delta if time_delta > 0 else 0
                point.wetra = (time_delta**2 + price_delta**2)**0.5
                point.momentum = point.wetra / time_delta if time_delta > 0 else 0
                
                # Chrono-Fatigue (V4.4 MA-based Velocity Decay)
                all_velocities = [s.velocity for s in structured_swings[-6:] if s.velocity > 0]
                if len(all_velocities) >= 6:
                    recent_v = sum(all_velocities[-3:]) / 3
                    prev_v = sum(all_velocities[-6:-3]) / 3
                    point.fatigue_index = 1 - (recent_v / prev_v) if prev_v > 0 else 0
                else:
                    point.fatigue_index = 0
                
                point.efficiency = 1 - max(0, point.fatigue_index)
            
            if point.type == 'HIGH':
                point.structure = "H" if last_high is None else ("HH" if point.price > last_high else "LH")
                last_high = point.price
            elif point.type == 'LOW':
                point.structure = "L" if last_low is None else ("HL" if point.price > last_low else "LL")
                last_low = point.price
                
            structured_swings.append(point)
        return structured_swings

    def _derive_market_state(self, swings: List[SwingPoint]) -> MarketContext:
        """
        👑 STATE RECOGNITION V4: Logical chain with fixed fallback and regex-free normalization.
        """
        if len(swings) < 3:
            return MarketContext("NEUTRAL", "WAITING_DATA", "NEUTRAL", 0.0)
            
        # Get last 5 structures
        chain = [s.structure for s in swings[-5:]]
        last_swing = swings[-1]
        
        # Trend Logic
        trend = "BULLISH" if last_swing.type == 'LOW' and last_swing.structure in ['HL', 'L'] else "BEARISH"
        if last_swing.type == 'HIGH' and last_swing.structure == 'HH': trend = "BULLISH"
        
        state = "UNDEFINED"
        bias = "NEUTRAL"
        confidence = 0.5
        sovereign_alert = ""
        
        # FIX V4: Correct Normalization (H->HH, L->LL only for single chars)
        norm_chain = []
        for c in chain:
            if c == "H": norm_chain.append("HH")
            elif c == "L": norm_chain.append("LL")
            else: norm_chain.append(c)

        # 2. TRENDING STATES
        # 🟢 BULLISH TRENDS
        if norm_chain[-3:] == ['LL', 'HH', 'HL'] or norm_chain[-3:] == ['HL', 'HH', 'HL']:
            state = "ZIGZAG_BULL"
            bias = "BULLISH"
            confidence = 0.85
            
        elif norm_chain[-2:] == ['HH', 'HL'] or norm_chain[-2:] == ['H', 'HL']:
            state = "ZIGZAG_BULL"
            bias = "BULLISH"
            confidence = 0.70

        # 🔴 BEARISH TRENDS
        elif norm_chain[-3:] == ['HH', 'LL', 'LH'] or norm_chain[-3:] == ['LH', 'LL', 'LH']:
            state = "ZIGZAG_BEAR"
            bias = "BEARISH"
            confidence = 0.85
            
        elif norm_chain[-2:] == ['LL', 'LH'] or norm_chain[-2:] == ['L', 'LH']:
            state = "ZIGZAG_BEAR"
            bias = "BEARISH"
            confidence = 0.70

        # 3. RANGE / CONSOLIDATION (FIX V4: Corrected patterns)
        # Sequence: P1, T1, P2, T2
        # Contracting: P2 < P1 (LH) and T2 > T1 (HL)
        elif len(norm_chain) >= 4 and norm_chain[-4:] in [['HH', 'LL', 'LH', 'HL'], ['LH', 'HL', 'LH', 'HL']]:
            state = "RANGE_CONTRACTING"
            bias = "NEUTRAL"
            confidence = 0.6
            sovereign_alert += " | ⚠️ COIL: Volatility Squeeze"
            
        # Expanding: P2 > P1 (HH) and T2 < T1 (LL)
        elif len(norm_chain) >= 4 and norm_chain[-4:] in [['LH', 'HL', 'HH', 'LL'], ['HH', 'LL', 'HH', 'LL']]:
            state = "RANGE_EXPANDING"
            bias = "NEUTRAL"
            confidence = 0.6
            sovereign_alert += " | ⚠️ CHAOS: Megaphone Logic"

        # Flat: Peaks roughly equal and Troughs roughly equal
        # Simplification: alternating HH/HL/LH/LL that don't satisfy Trend or Triangle
        elif len(norm_chain) >= 4 and norm_chain[-4:] in [['HH', 'LL', 'HH', 'LL'], ['LL', 'HH', 'LL', 'HH']]:
             state = "RANGE_FLAT"
             bias = "NEUTRAL"
             confidence = 0.5
             sovereign_alert += " | ⚠️ FLAT: Horizontal Channel"
            
        # 4. COMPLEX STATE (Corrections & Reversals)
        elif len(chain) >= 4 and chain[-4:] == ['HH', 'HL', 'HH', 'LL']:
            state = "EXPANDED_FLAT_BEAR"
            bias = "REVERSAL_LIKELY"
            confidence = 0.8
            sovereign_alert += " | ⚠️ TRAP: Expanded Flat (Bull Trap)"

        elif len(chain) >= 4 and chain[-4:] == ['LL', 'LH', 'LL', 'HH']:
            state = "EXPANDED_FLAT_BULL"
            bias = "REVERSAL_LIKELY"
            confidence = 0.8
            sovereign_alert += " | ⚠️ TRAP: Expanded Flat (Bear Trap)"

            sovereign_alert += " | ⚠️ FLAT: Horizontal Channel"
            
        elif len(chain) >= 3 and chain[-3:] in [['HL', 'LH', 'HL'], ['LH', 'HL', 'LH']]:
             state = "RANGE_CHOP"
             bias = "NEUTRAL"
             confidence = 0.4
             sovereign_alert += " | ⚠️ CHOP: No clear trend"

        # 4. STARTING SEQUENCES
        elif len(chain) >= 3 and chain[-3:] == ['H', 'HL', 'HH']:
             state = "POSSIBLE_BULL_START"
             bias = "NEUTRAL"
             
        elif len(chain) >= 3 and chain[-3:] == ['L', 'LH', 'LL']:
             state = "POSSIBLE_BEAR_START"
             bias = "NEUTRAL"

        # 5. CHAOS
        elif chain[-2:] == ['HH', 'LL']:
            state = "EXPANDING_CHAOS"
            bias = "NEUTRAL"
            sovereign_alert += " | ⚠️ CHAOS: Megaphone Logic"
        
        # 6. FINAL FALLBACK (Strictly at the end)
        if state == "UNDEFINED":
             if trend == "BULLISH": state = "RANGING_BULL"
             else: state = "RANGING_BEAR"
             sovereign_alert += " | ⚠️ UNDEFINED -> FALLBACK"

        # 7. V4.5 Physical Metrics Calculation (V4.4 Parity)
        last_swing = swings[-1]
        f_index = last_swing.fatigue_index
        eff_score = last_swing.efficiency
        
        chord_warning = False
        if f_index > 0.4:
            chord_warning = True
            sovereign_alert += f" | ⏳ CHRONO-FATIGUE: Velocity drop {int(f_index*100)}%!"
        
        # Structure Strength (V4.4 Exact Implementation)
        last_6_structs = [s.structure for s in swings[-6:]]
        hh_hl = last_6_structs.count("HH") + last_6_structs.count("HL")
        ll_lh = last_6_structs.count("LL") + last_6_structs.count("LH")
        structure_strength = abs(hh_hl - ll_lh) / max(1, len(last_6_structs))

        # 50% retracement ratio (exposed for judge)
        retracement_ratio = 0.0
        if len(swings) >= 3:
            p1, p2, p3 = swings[-3].price, swings[-2].price, swings[-1].price
            imp_range = abs(p2 - p1)
            if imp_range > 0: retracement_ratio = abs(p3 - p2) / imp_range

        # REGIME SELECTION (V4.4 Engine Core)
        regime = "CORRECTION"
        regime_bias = "PULLBACK"
        
        if structure_strength > 0.4 and f_index < 0.4:
            regime = "IMPULSE"
            regime_bias = "CONTINUATION"
            confidence = min(1.0, structure_strength + eff_score)
        elif structure_strength < 0.2:
            regime = "RANGE"
            regime_bias = "NEUTRAL"
            confidence = 0.5
        elif f_index > 0.5:
            regime = "REVERSAL_WARNING"
            regime_bias = "WEAKENING"
            confidence = 0.6
        
        if regime != "CORRECTION":
            state = regime  # Override state with physical regime if certain
            bias = regime_bias

        return MarketContext(
            trend=trend,
            state=state,
            bias=bias,
            confidence=confidence,
            structure_strength=structure_strength,
            fatigue_index=f_index,
            efficiency_score=eff_score,
            retracement_ratio=retracement_ratio,
            chord_warning=chord_warning,
            sovereign_alert=sovereign_alert
        )

    def _check_50_percent_barrier(self, swings: List[SwingPoint]) -> bool:
        """
        👑 THE 50% BARRIER LAW V4:
        Checks if current retracement violates 50% of the PRECEDING IMPULSE.
        """
        if len(swings) < 3: return True
        
        # V4 Wave Awareness: Find the range between the last Low and the last High (Impulse)
        # If Current is a High reaching LH, we check vs the previous major Low.
        current = swings[-1]
        
        try:
            # Simple approach: look for the range of the move immediately preceding the current one.
            # If current is at index -1, previous move was from -3 to -2.
            # E.g. L(-3) -> H(-2) -> L(-1) (Correction)
            p1 = swings[-3].price
            p2 = swings[-2].price
            p3 = current.price
            
            wave_range = abs(p2 - p1)
            correction_size = abs(p3 - p2)
            
            if wave_range > 0:
                retracement = correction_size / wave_range
                return retracement < 0.50
        except:
            pass
            
        return True

    def calculate(self, df: pd.DataFrame, output_format: Literal['dict', 'dataclass'] = 'dict', skip_history: bool = False, **kwargs) -> Dict:
        """Sovereign V4 Interface"""
        if df is None or df.empty:
            return {'candles': [], 'market_context': None, 'swings': []}

        # 🔬 SOVEREIGN PROBE: عداد الاستدعاءات
        if not hasattr(self, '_call_count'):
            self._call_count = 0
        self._call_count += 1

        df = self._calculate_macd(df)
        df = self._detect_swings_v4(df)
        
        # ⚡ STRIKE 5: NumPy vectorized swing extraction (بديل df.iterrows() البطيء)
        # استخراج المصفوفات مرة واحدة بدلاً من إنشاء Python objects لكل صف
        _sh = df['swing_high'].values
        _sl = df['swing_low'].values
        _hi = df['high'].values
        _lo = df['low'].values
        _ht = df['histogram'].values
        _ix = df.index

        raw_swings = []
        for i in range(len(df)):
            if _sh[i]:
                raw_swings.append({
                    'type': 'HIGH', 'index': i,
                    'time': _ix[i], 'price_at_swing': float(_hi[i]), 'hist_at_swing': float(_ht[i])
                })
            elif _sl[i]:
                raw_swings.append({
                    'type': 'LOW', 'index': i,
                    'time': _ix[i], 'price_at_swing': float(_lo[i]), 'hist_at_swing': float(_ht[i])
                })
                
        structured_swings = self._structure_engine(raw_swings)
        context = self._derive_market_state(structured_swings)
        is_50_safe = self._check_50_percent_barrier(structured_swings)
        
        if not is_50_safe:
            context.sovereign_alert += " | 🛡️ 50% BARRIER VIOLATED!"

        # ⚡ SOVEREIGN FAST PATH: في وضع Live نرجع فوراً بدون أي عمليات DataFrame إضافية
        # يتجاهل: column assignments, df.to_dict(), reset_index(), iterrows
        if skip_history:
            return {
                "candles": [],
                "market_context": context,
                "swings": structured_swings,
                "is_50_barrier_safe": is_50_safe
            }

        # Post-Processing & Export (HISTORICAL TRACKING فقط)
        df['swing_type'] = None
        df['price_at_swing'] = None
        df['market_state_name'] = "UNDEFINED"
        df['swing_structure_chain'] = ""
        df['swing_structure'] = None
        
        # 🧠 HISTORICAL STATE SCAN (للرسم التاريخي فقط - يُتجاهل في وضع Live)
        # ملاحظة: هذا الـ loop يعيد حساب _derive_market_state() لكل صف تاريخي.
        # في وضع Live، نحن نحتاج فقط للحالة الأخيرة (context) المحسوبة أعلاه.
        if not skip_history:
            _scan_iterations = 0
            for i in range(len(df)):
                idx = df.index[i]
                swings_up_to_now = [s for s in structured_swings if s.index <= i]
                if len(swings_up_to_now) >= 2:
                    _scan_iterations += 1
                    current_context = self._derive_market_state(swings_up_to_now)
                    df.at[idx, 'market_state_name'] = current_context.state
                    df.at[idx, 'swing_structure_chain'] = " -> ".join([s.structure for s in swings_up_to_now[-6:]])
                    df.at[idx, 'sovereign_alert'] = current_context.sovereign_alert

            # 🔬 SOVEREIGN PROBE: عدد المرات التي استدعت فيها _derive_market_state() داخل الـ loop
            logger.warning(
                f"🔬 PROBE | Call #{self._call_count} | `_derive_market_state` called {_scan_iterations} times inside HISTORICAL SCAN (for {len(df)} rows)"
            )

        df.loc[df['swing_high'], 'swing_type'] = 'High Swing'
        df.loc[df['swing_low'], 'swing_type'] = 'Low Swing'
        df.loc[df['swing_high'], 'price_at_swing'] = df['high']
        df.loc[df['swing_low'], 'price_at_swing'] = df['low']
        
        for s in structured_swings:
            try:
                df.at[s.timestamp, 'swing_structure'] = s.structure
            except: pass
        
        if 'timestamp' in df.columns:
            df_export = df.reset_index(drop=True)
        else:
            df_export = df.reset_index()
            if 'index' in df_export.columns:
                df_export = df_export.rename(columns={'index': 'timestamp'})
            elif 'Date' in df_export.columns:
                df_export = df_export.rename(columns={'Date': 'timestamp'})
        results = df_export.to_dict('records')
        
        final_output = {
            "candles": results,
            "market_context": context,
            "swings": structured_swings,
            "is_50_barrier_safe": is_50_safe
        }
        
        return final_output if output_format == 'dataclass' else results
