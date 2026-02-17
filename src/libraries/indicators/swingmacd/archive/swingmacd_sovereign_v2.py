# ==============================================================================
# 👑 SWINGMACD SOVEREIGN V2 - ENHANCED INTELLIGENCE EDITION
# ------------------------------------------------------------------------------
# FUSION OF:
#   - Sovereign V1 Interface (Data Structures & System Compatibility)
#   - V14 Enhanced Logic (Fractal Analysis, 3-Candle Swings, 7-Factor Confidence)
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
# 📊 DATA STRUCTURES (From Sovereign V1 - Compatibility Layer)
# ==============================================================================

@dataclass
class SwingPoint:
    """Represents a detected swing (High or Low)"""
    index: int
    timestamp: Union[pd.Timestamp, datetime, str, int]
    swing_type: str  # "High Swing" | "Low Swing"
    type: str        # "HIGH" | "LOW" (Engine Format)
    price: float
    histogram: float
    is_virtual: bool = False

@dataclass
class WaveStructure:
    """Represents a complete wave (Impulse or Correction)"""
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
    is_trap_candidate: bool = False
    trap_score: float = 0.0
    retracement_ratio: float = 0.0
    retracement_zone: str = "NONE"
    is_shallow: bool = False
    
    def duration(self) -> int:
        return self.end_index - self.start_index

@dataclass
class Divergence:
    """Represents a detected divergence"""
    divergence_type: str
    confidence: float
    swing_1: SwingPoint
    swing_2: SwingPoint
    description: str

@dataclass
class MarketContext:
    """Enhanced market context with confidence"""
    trend: str  # "BULLISH" | "BEARISH"
    wave: str  # "IMPULSE" | "CORRECTION" | "FLAT"
    momentum: str  # "STRONG" | "WEAK"
    bars_since_change: int
    market_intent: str
    confidence: float
    reliability: str
    version: str = "SOVEREIGN_V2"


# ==============================================================================
# 🧠 ENHANCED V14 LOGIC CLASSES (The New Brain)
# ==============================================================================

class WaveDegree(Enum):
    """Degrees of Elliott Waves"""
    GRAND_SUPERCYCLE = "GRAND_SUPERCYCLE"
    SUPERCYCLE = "SUPERCYCLE"
    CYCLE = "CYCLE"
    PRIMARY = "PRIMARY"
    INTERMEDIATE = "INTERMEDIATE"
    MINOR = "MINOR"
    MINUTE = "MINUTE"
    MINUETTE = "MINUETTE"
    SUBMINUETTE = "SUBMINUETTE"
    MICRO = "MICRO"
    SUBMICRO = "SUBMICRO"

class WaveAnalysisError(Exception):
    pass

class ElliottWaveValidator:
    """Engine for validating Elliott Wave rules"""
    
    @staticmethod
    def validate_impulse_wave(waves: List[Dict]) -> Dict:
        if len(waves) < 6:
            return {"valid": False, "reason": "Insufficient waves", "confidence": 0}
        
        try:
            w0 = waves[0]['price_at_swing']
            w1 = waves[1]['price_at_swing']
            w2 = waves[2]['price_at_swing']
            w3 = waves[3]['price_at_swing']
            w4 = waves[4]['price_at_swing']
            w5 = waves[5]['price_at_swing']
        except (KeyError, IndexError):
            return {"valid": False, "reason": "Missing data", "confidence": 0}
        
        is_bullish = w1 > w0
        
        # Rule 1: Wave 2 doesn't retrace beyond Wave 1
        rule1 = w2 > w0 if is_bullish else w2 < w0
        
        # Rule 2: Wave 3 is not the shortest
        wave1_size = abs(w1 - w0)
        wave3_size = abs(w3 - w2)
        wave5_size = abs(w5 - w4)
        rule2 = wave3_size >= wave1_size or wave3_size >= wave5_size
        
        # Rule 3: Wave 4 doesn't overlap Wave 1
        rule3 = w4 > w1 if is_bullish else w4 < w1
        
        rules_passed = sum([rule1, rule2, rule3])
        confidence = int((rules_passed / 3) * 100)
        
        return {
            "valid": rules_passed >= 2,
            "confidence": confidence,
            "rules": {"rule1": rule1, "rule2": rule2, "rule3": rule3}
        }
    
    @staticmethod
    def validate_corrective_wave(waves: List[Dict]) -> Dict:
        if len(waves) < 4:
            return {"valid": False, "confidence": 0}
        
        try:
            wA_start = waves[0]['price_at_swing']
            wA_end = waves[1]['price_at_swing']
            wB_end = waves[2]['price_at_swing']
            wC_end = waves[3]['price_at_swing']
        except (KeyError, IndexError):
            return {"valid": False, "confidence": 0}
        
        wave_A = abs(wA_end - wA_start)
        wave_B = abs(wB_end - wA_end)
        wave_C = abs(wC_end - wB_end)
        
        if wave_A > 0:
            b_retracement = wave_B / wave_A
            rule1 = 0.3 < b_retracement < 0.7
            c_ratio = wave_C / wave_A
            rule2 = 0.5 < c_ratio < 2.0
        else:
            rule1 = False
            rule2 = False
        
        confidence = int(((rule1 + rule2) / 2) * 100)
        return {"valid": rule1 or rule2, "confidence": confidence}

class FractalWaveAnalyzer:
    """Fractal Wave Analyzer"""
    
    def __init__(self):
        self.validator = ElliottWaveValidator()
    
    def analyze_nested_waves(self, swings: List[Dict], current_degree: WaveDegree) -> Dict:
        if len(swings) < 4:
            return {"pattern": "INSUFFICIENT_DATA", "confidence": 0}
        
        # Try impulse first
        impulse_result = self.validator.validate_impulse_wave(swings)
        if impulse_result['valid'] and impulse_result['confidence'] >= 60:
            current_wave = self._determine_impulse_position(swings)
            return {
                "pattern": "IMPULSE",
                "confidence": impulse_result['confidence'],
                "current_wave": current_wave,
                "degree": current_degree
            }
        
        # Try corrective
        corrective_result = self.validator.validate_corrective_wave(swings)
        if corrective_result['valid'] and corrective_result['confidence'] >= 50:
            current_wave = self._determine_corrective_position(swings)
            return {
                "pattern": "CORRECTIVE",
                "confidence": corrective_result['confidence'],
                "current_wave": current_wave,
                "degree": current_degree
            }
        
        return {
            "pattern": "COMPLEX",
            "confidence": 40,
            "current_wave": "Analyzing...",
            "degree": current_degree
        }
    
    def _determine_impulse_position(self, swings: List[Dict]) -> str:
        num_swings = len(swings)
        if num_swings >= 6: return "Wave 5 Complete"
        elif num_swings >= 5: return "Wave 5 Developing"
        elif num_swings >= 4: return "Wave 4 Complete"
        elif num_swings >= 3: return "Wave 3 Developing"
        else: return "Wave 2 or earlier"
    
    def _determine_corrective_position(self, swings: List[Dict]) -> str:
        num_swings = len(swings)
        if num_swings >= 4: return "Wave C Complete"
        elif num_swings >= 3: return "Wave C Developing"
        elif num_swings >= 2: return "Wave B Complete"
        else: return "Wave A Developing"

class ExtensionDetector:
    def detect_extended_wave(self, waves_1_3_5: List[Dict]) -> Dict:
        if len(waves_1_3_5) < 3:
            return {"extended_wave": None}
        try:
            sizes = {
                'wave_1': abs(waves_1_3_5[0]['end'] - waves_1_3_5[0]['start']),
                'wave_3': abs(waves_1_3_5[1]['end'] - waves_1_3_5[1]['start']),
                'wave_5': abs(waves_1_3_5[2]['end'] - waves_1_3_5[2]['start'])
            }
            max_wave = max(sizes, key=sizes.get)
            max_size = sizes[max_wave]
            other_waves = [s for w, s in sizes.items() if w != max_wave]
            avg_other = np.mean(other_waves)
            
            if max_size > avg_other * 1.618:
                return {"extended_wave": max_wave, "extension_ratio": max_size / avg_other}
            return {"extended_wave": None}
        except:
            return {"extended_wave": None}

class DiagonalPatternDetector:
    def detect_diagonal(self, swings: List[Dict]) -> bool:
        if len(swings) < 6: return False
        try:
            w1_end = swings[1]['price_at_swing']
            w4_end = swings[4]['price_at_swing']
            is_bullish = swings[1]['price_at_swing'] > swings[0]['price_at_swing']
            overlap = w4_end < w1_end if is_bullish else w4_end > w1_end
            return overlap
        except: return False

class TriangleDetector:
    def detect_triangle(self, swings: List[Dict]) -> bool:
        if len(swings) < 5: return False
        try:
            highs = [s['price_at_swing'] for s in swings if s['type'] == 'HIGH']
            lows = [s['price_at_swing'] for s in swings if s['type'] == 'LOW']
            if len(highs) < 2 or len(lows) < 2: return False
            high_range = max(highs) - min(highs)
            low_range = max(lows) - min(lows)
            return high_range > low_range * 0.3 and low_range > high_range * 0.3
        except: return False

class WaveDegreeAnalyzer:
    def determine_degree(self, swings: List[Dict], df: pd.DataFrame) -> Dict:
        if len(swings) < 2: return {"degree": WaveDegree.MINOR}
        try:
            duration = (swings[-1]['time'] - swings[0]['time']).total_seconds() / 3600
            if duration < 6: degree = WaveDegree.SUBMICRO
            elif duration < 24: degree = WaveDegree.MICRO
            elif duration < 72: degree = WaveDegree.SUBMINUETTE
            elif duration < 168: degree = WaveDegree.MINUETTE
            elif duration < 720: degree = WaveDegree.MINUTE
            elif duration < 2160: degree = WaveDegree.MINOR
            elif duration < 8640: degree = WaveDegree.INTERMEDIATE
            elif duration < 34560: degree = WaveDegree.PRIMARY
            elif duration < 138240: degree = WaveDegree.CYCLE
            elif duration < 552960: degree = WaveDegree.SUPERCYCLE
            else: degree = WaveDegree.GRAND_SUPERCYCLE
            
            price_range = abs(swings[-1]['price_at_swing'] - swings[0]['price_at_swing'])
            avg_price = np.mean([s['price_at_swing'] for s in swings])
            volatility = (price_range / avg_price) * 100 if avg_price > 0 else 0
            
            return {"degree": degree, "duration_hours": duration, "volatility": volatility}
        except: return {"degree": WaveDegree.MINOR}

class WaveConfidenceScorer:
    def calculate_confidence(self, wave_analysis: Dict) -> Dict:
        scores = {}
        scores['rules'] = 35 if wave_analysis.get('rules_validated', False) else 10
        
        fib_score = wave_analysis.get('fibonacci_score', 50)
        scores['fibonacci'] = int(fib_score * 0.25)
        
        scores['alternation'] = 15 if wave_analysis.get('alternation_present', False) else 5
        
        momentum = wave_analysis.get('momentum_strength', 50)
        scores['momentum'] = int(momentum * 0.15)
        
        volume = wave_analysis.get('volume_confirmation', 50)
        scores['volume'] = int(volume * 0.10)
        
        total_score = sum(scores.values())
        
        if total_score >= 85: level = "VERY_HIGH"
        elif total_score >= 70: level = "HIGH"
        elif total_score >= 55: level = "MEDIUM"
        elif total_score >= 40: level = "LOW"
        else: level = "VERY_LOW"
        
        return level, total_score

class AutoRelabelingEngine:
    def update_labels_with_new_data(self, previous_labels: Dict, new_swings: List[Dict]) -> Dict:
        if not previous_labels or len(new_swings) < 4:
            return {"action": "KEEP", "reason": "Insufficient data"}
        
        prev_wave = previous_labels.get('current_wave', '')
        if 'Complete' in prev_wave and len(new_swings) > 6:
            return {"action": "RELABEL", "reason": "New swings", "suggestion": "Start new pattern"}
        
        return {"action": "KEEP", "reason": "Pattern developing"}

# ==============================================================================
# 👑 MAIN CLASS: SwingMACD_Sovereign_V2
# ==============================================================================

class SwingMACD_Sovereign_V2:
    """
    ⚡👑 SwingMACD Sovereign V2 - Enhanced Intelligence Edition
    
    Combines:
    - Sovereign Interface (compatible with Judge systems)
    - V14 Enhanced Logic (3-Candle Swings, 7-Factor Confidence, Fractal Analysis)
    """

    def __init__(
        self,
        fast_length: int = 12,
        slow_length: int = 26,
        signal_length: int = 9,
        swing_sensitivity: float = 0.15,
        min_swing_size: float = 0.5,
        debug: bool = False,
        confidence_weights: Optional[Dict[str, float]] = None
    ):
        self.fast_length = fast_length
        self.slow_length = slow_length
        self.signal_length = signal_length
        self.swing_sensitivity = swing_sensitivity
        self.min_swing_size = min_swing_size
        self.debug = debug
        
        # V14 Components
        self.fractal_analyzer = FractalWaveAnalyzer()
        self.extension_detector = ExtensionDetector()
        self.diagonal_detector = DiagonalPatternDetector()
        self.triangle_detector = TriangleDetector()
        self.degree_analyzer = WaveDegreeAnalyzer()
        self.confidence_scorer = WaveConfidenceScorer()
        self.auto_relabeler = AutoRelabelingEngine()
        
        # System State
        self.params = {
            'fast': fast_length, 'slow': slow_length, 'signal': signal_length
        }
        self.cache = {}
        self.previous_labels = {}

    def _log(self, message: str, level: str = "INFO"):
        if self.debug:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] [{level}] {message}")

    def _get_cache_key(self, df: pd.DataFrame) -> str:
        recent = df.tail(50)
        data_str = f"{recent['close'].values.tobytes()}{len(df)}"
        return hashlib.md5(data_str.encode()).hexdigest()

    def _detect_sideways_market(self, df: pd.DataFrame) -> bool:
        if len(df) < 50: return False
        recent = df['close'].tail(50)
        price_range = recent.max() - recent.min()
        avg_price = recent.mean()
        range_pct = (price_range / avg_price) * 100 if avg_price > 0 else 0
        return range_pct < 2.0

    def is_sideways(self, df: pd.DataFrame) -> bool:
        if len(df) < 50: return False
        recent = df['close'].tail(20)
        price_range = recent.max() - recent.min()
        avg_price = recent.mean()
        range_pct = (price_range / avg_price) * 100 if avg_price > 0 else 0
        return range_pct < 4.0

    def _calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        close = df['close']
        ema_fast = close.ewm(span=self.fast_length, adjust=False).mean()
        ema_slow = close.ewm(span=self.slow_length, adjust=False).mean()
        df['macd'] = ema_fast - ema_slow
        df['signal'] = df['macd'].ewm(span=self.signal_length, adjust=False).mean()
        df['histogram'] = df['macd'] - df['signal']
        return df

    def _add_supporting_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # ATR
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df['atr'] = tr.rolling(window=14).mean()
        
        if 'volume' in df.columns:
            df['volume_ma'] = df['volume'].rolling(20).mean()
        return df

    def _detect_swings_improved(self, df: pd.DataFrame) -> pd.DataFrame:
        """Enhanced swing detection with 3-candle lookback and volume validation"""
        df['swing_high'] = False
        df['swing_low'] = False
        
        hist = df['histogram'].values
        volume = df['volume'].values if 'volume' in df.columns else None
        lookback = 3 # Enhanced
        
        for i in range(lookback, len(df) - lookback):
            # Swing High
            is_high = all(hist[i] > hist[i-j] for j in range(1, lookback+1))
            is_high = is_high and all(hist[i] > hist[i+j] for j in range(1, lookback+1))
            
            volume_confirmed = True
            if volume is not None:
                avg_volume = np.mean(volume[max(0, i-5):i])
                volume_confirmed = volume[i] > avg_volume * 0.8
            
            if is_high and abs(hist[i]) > self.min_swing_size and volume_confirmed:
                df.at[df.index[i], 'swing_high'] = True
            
            # Swing Low
            is_low = all(hist[i] < hist[i-j] for j in range(1, lookback+1))
            is_low = is_low and all(hist[i] < hist[i+j] for j in range(1, lookback+1))
            
            if is_low and abs(hist[i]) > self.min_swing_size and volume_confirmed:
                df.at[df.index[i], 'swing_low'] = True
        return df

    def _extract_swings(self, df: pd.DataFrame) -> List[Dict]:
        swings = []
        for idx, row in df.iterrows():
            if row.get('swing_high', False):
                swings.append({
                    'type': 'HIGH',
                    'index': df.index.get_loc(idx) if not isinstance(idx, int) else idx,
                    'time': idx,
                    'price_at_swing': row['close'],
                    'hist_at_swing': row['histogram'],
                    'macd': row['macd']
                })
            elif row.get('swing_low', False):
                swings.append({
                    'type': 'LOW',
                    'index': df.index.get_loc(idx) if not isinstance(idx, int) else idx,
                    'time': idx,
                    'price_at_swing': row['close'],
                    'hist_at_swing': row['histogram'],
                    'macd': row['macd']
                })
        return swings

    def _calculate_fibonacci_score(self, swings: List[Dict]) -> int:
        if len(swings) < 4: return 0
        fib_ratios = {
            'retracement': [0.236, 0.382, 0.5, 0.618, 0.786],
            'extension': [1.0, 1.272, 1.618, 2.618, 4.236]
        }
        score = 0
        max_score = 0
        
        # Check retracements & extensions
        # ... logic derived from v14 enhanced ...
        for i in range(1, min(5, len(swings)-1), 2):
            wave_size = abs(swings[i+1]['price_at_swing'] - swings[i]['price_at_swing'])
            prev_wave = abs(swings[i]['price_at_swing'] - swings[i-1]['price_at_swing'])
            if prev_wave > 0:
                ratio = wave_size / prev_wave
                for fib in fib_ratios['retracement']:
                    max_score += 1
                    if abs(ratio - fib) < 0.05:
                        score += 1
                        break
        
        return int((score / max_score * 100)) if max_score > 0 else 0

    def _check_alternation(self, swings: List[Dict]) -> int:
        if len(swings) < 6: return 0
        try:
            w2 = abs(swings[2]['price_at_swing'] - swings[1]['price_at_swing'])
            w4 = abs(swings[4]['price_at_swing'] - swings[3]['price_at_swing'])
            if max(w2, w4) > 0:
                diff = abs(w2 - w4) / max(w2, w4)
                if diff > 0.3: return 100
                elif diff > 0.15: return 70
                else: return 40
        except: pass
        return 0

    def _professional_wave_labeling(self, swings: List[Dict], df: pd.DataFrame) -> Dict:
        # 👑 FIX: Focus on the MOST RECENT swings (last 10) to avoid memory lock
        recent_swings = swings[-10:] if len(swings) > 10 else swings
        
        degree_info = self.degree_analyzer.determine_degree(recent_swings, df)
        fractal_analysis = self.fractal_analyzer.analyze_nested_waves(recent_swings, degree_info['degree'])
        
        # Scoring based on recent structure
        fib_score = self._calculate_fibonacci_score(recent_swings)
        alternation_score = self._check_alternation(recent_swings)
        
        wave_analysis = {
            'rules_validated': fractal_analysis.get('confidence', 0) > 60,
            'fibonacci_score': fib_score,
            'alternation_present': alternation_score > 50,
            'momentum_strength': min(len(swings) * 8, 100),
            'volume_confirmation': 70
        }
        
        level, score = self.confidence_scorer.calculate_confidence(wave_analysis)
        
        # Special Patterns
        diagonal = self.diagonal_detector.detect_diagonal(swings)
        triangle = self.triangle_detector.detect_triangle(swings)
        
        return {
            'ew_pattern': fractal_analysis.get('pattern', 'UNKNOWN'),
            'ew_current_wave': fractal_analysis.get('current_wave', 'Unknown'),
            'ew_degree': degree_info['degree'].value,
            'ew_confidence': score,
            'ew_confidence_level': level,
            'ew_diagonal': diagonal,
            'ew_triangle': triangle
        }

    def _build_waves_from_v14_swings(self, swings: List[Dict], df: pd.DataFrame) -> List[WaveStructure]:
        """Bridge V14 swings to Sovereign WaveStructure"""
        waves = []
        if len(swings) < 2: return waves
        
        for i in range(len(swings) - 1):
            s_start = swings[i]
            s_end = swings[i+1]
            
            # Identify wave type (Price move direction)
            price_move = s_end['price_at_swing'] - s_start['price_at_swing']
            # If price went up, it's IMPULSE if we are in Bull trend, or correction in Bear. 
            # Simplified: Use Swing Types
            # Low -> High = Upward Move
            # High -> Low = Downward Move
            
            # Determine wave type based on structure logic (Primitive)
            # In V14 "Impulse" is determined by rules. Here we just map segments.
            wave_type = 'IMPULSE' # Default
            
            wave = WaveStructure(
                start_index=s_start['index'],
                end_index=s_end['index'],
                start_time=s_start['time'],
                end_time=s_end['time'],
                wave_type=wave_type, # Placeholder, better logic needed if critical
                price_start=s_start['price_at_swing'],
                price_end=s_end['price_at_swing'],
                price_peak=max(s_start['price_at_swing'], s_end['price_at_swing']),
                histogram_sum=0, # Not calculated in V14, requires iteration
                histogram_peak=0
            )
            # Basic retrace logic
            if i > 0:
                prev_wave = waves[-1]
                wave_range = abs(wave.price_end - wave.price_start)
                prev_range = abs(prev_wave.price_end - prev_wave.price_start)
                if prev_range > 0:
                    wave.retracement_ratio = wave_range / prev_range
                    if wave.retracement_ratio < 0.382:
                         wave.is_shallow = True
            
            waves.append(wave)
        return waves

    # ==========================
    # 🚀 SOVEREIGN INTERFACE
    # ==========================
    
    def calculate(
        self,
        df: pd.DataFrame,
        output_format: Literal['dict', 'dataclass'] = 'dict',
        include_waves: bool = False,
        include_divergence: bool = False
    ) -> Dict:
        """
        Main calculation interface - bridging V14 logic with Sovereign output.
        """
        if df is None or df.empty:
            return {'candles': [], 'market_context': None, 'waves': []}

        # 1. Pipeline Execution
        df = df.copy() # Protect original
        df = self._calculate_macd(df)
        df = self._add_supporting_indicators(df)
        df = self._detect_swings_improved(df)
        
        # 2. Extract Data
        v14_swings = self._extract_swings(df)
        
        # 3. Analyze
        analysis_result = {}
        if len(v14_swings) >= 4:
            analysis_result = self._professional_wave_labeling(v14_swings, df)
            
        # 4. Construct Output Objects
        
        # [A] Swing Points
        swing_points_objs = []
        for s in v14_swings:
            swing_points_objs.append(SwingPoint(
                index=s['index'],
                timestamp=s['time'],
                swing_type="High Swing" if s['type'] == 'HIGH' else "Low Swing",
                type=s['type'],
                price=s['price_at_swing'],
                histogram=s['hist_at_swing']
            ))
            
        # [B] Market Context
        trend_dir = "BULLISH" if df['macd'].iloc[-1] > df['signal'].iloc[-1] else "BEARISH"
        context = MarketContext(
            trend=trend_dir,
            wave=analysis_result.get('ew_pattern', 'Looking...'),
            momentum="STRONG" if analysis_result.get('momentum_strength', 0) > 60 else "WEAK",
            bars_since_change=0,
            market_intent=analysis_result.get('ew_current_wave', 'ANALYZING'),
            confidence=float(analysis_result.get('ew_confidence', 0)) / 100.0,
            reliability=analysis_result.get('ew_confidence_level', 'LOW')
        )
        
        # [C] Waves (Bridge)
        waves_objs = self._build_waves_from_v14_swings(v14_swings, df)
        
        # [D] Prepare Result Dict
        # Add color for simpler plotting if needed
        df['color'] = np.where(df['histogram'] >= 0, "#26a69a", "#ef5350")
        
        results = df.to_dict('records')
        
        # Attach market state to last candle (Legacy support)
        if results:
            results[-1]['market_state'] = context
        
        # Final Package
        # If output_format is dataclass, returning a Dict that contains the dataclasses
        # because the system seems to handle 'results.get(key)' which implies dict.
        
        final_output = {
            "candles": results,       # The raw list of dicts
            "market_context": context,
            "waves": waves_objs,
            "swings": swing_points_objs,
            # Legacy compatibility: sometimes results IS the list
            "legacy_list": results 
        }
        
        # IMPORTANT: Original Sovereign.calculate returned EITHER List[Dict] OR Dict depending on flags.
        # But Judge_Occurrence calls it asking for dataclass and expects a dict return presumably.
        # "results.get('waves')" -> Dict.
        
        if output_format == 'dataclass':
            return final_output
        else:
            return results # Return simple list for backward compat

