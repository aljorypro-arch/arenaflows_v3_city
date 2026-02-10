# ==============================================================================
# 🏛️ SOVEREIGN CORE LAW: SWINGMACD V13
# ------------------------------------------------------------------------------
# EVOLUTION FROM v12 → v13
# ✅ ENHANCED ELLIOTT WAVE DETECTION
# ✅ STRICT RULE VALIDATION
# ✅ CONFIDENCE SCORING SYSTEM
# ✅ SMART WAVE COUNTING
# ✅ IMPROVED DEGREE DETECTION
# ==============================================================================
import pandas_ta as ta
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from numba import jit
from typing import Dict, List, Optional, Tuple
from enum import Enum


# ==============================================================================
# 🌊 ELLIOTT WAVE VALIDATOR - STRICT RULES ENGINE
# ==============================================================================
class ElliottWaveValidator:
    """
    التحقق الصارم من قواعد موجات إليوت الثلاث الأساسية
    """
    
    @staticmethod
    def validate_impulse_wave(swings: List[Dict]) -> Dict:
        """
        قواعد الموجة الدافعة (1-2-3-4-5):
        
        RULE 1: الموجة 2 لا تتجاوز بداية الموجة 1
        RULE 2: الموجة 3 ليست الأقصر (عادة الأطول)
        RULE 3: الموجة 4 لا تتداخل مع الموجة 1
        """
        if len(swings) < 6:  # Need 6 points for 5 waves
            return {
                "valid": False, 
                "reason": "Insufficient swings for impulse (need 6+)",
                "confidence": 0
            }
        
        try:
            w0 = swings[0]['price_at_swing']  # Start
            w1 = swings[1]['price_at_swing']  # Wave 1 end
            w2 = swings[2]['price_at_swing']  # Wave 2 end
            w3 = swings[3]['price_at_swing']  # Wave 3 end
            w4 = swings[4]['price_at_swing']  # Wave 4 end
            w5 = swings[5]['price_at_swing']  # Wave 5 end
        except (KeyError, IndexError):
            return {"valid": False, "reason": "Missing price data", "confidence": 0}
        
        # Determine direction
        is_bullish = w1 > w0
        
        # RULE 1: Wave 2 doesn't retrace beyond start of Wave 1
        if is_bullish:
            if w2 <= w0:
                return {
                    "valid": False, 
                    "rule_violated": 1,
                    "reason": "Wave 2 retraced beyond Wave 1 start",
                    "confidence": 0
                }
        else:
            if w2 >= w0:
                return {
                    "valid": False, 
                    "rule_violated": 1,
                    "reason": "Wave 2 retraced beyond Wave 1 start",
                    "confidence": 0
                }
        
        # RULE 2: Wave 3 is not the shortest
        wave_1_size = abs(w1 - w0)
        wave_3_size = abs(w3 - w2)
        wave_5_size = abs(w5 - w4)
        
        if wave_3_size < wave_1_size and wave_3_size < wave_5_size:
            return {
                "valid": False, 
                "rule_violated": 2,
                "reason": "Wave 3 is the shortest",
                "confidence": 0,
                "wave_sizes": {
                    "wave_1": wave_1_size,
                    "wave_3": wave_3_size,
                    "wave_5": wave_5_size
                }
            }
        
        # RULE 3: Wave 4 doesn't overlap Wave 1
        if is_bullish:
            if w4 <= w1:
                return {
                    "valid": False, 
                    "rule_violated": 3,
                    "reason": "Wave 4 overlaps Wave 1",
                    "confidence": 0
                }
        else:
            if w4 >= w1:
                return {
                    "valid": False, 
                    "rule_violated": 3,
                    "reason": "Wave 4 overlaps Wave 1",
                    "confidence": 0
                }
        
        # Calculate confidence based on ideal characteristics
        confidence = ElliottWaveValidator._calculate_impulse_confidence(
            w0, w1, w2, w3, w4, w5, is_bullish
        )
        
        return {
            "valid": True, 
            "confidence": confidence,
            "pattern": "IMPULSE",
            "direction": "BULLISH" if is_bullish else "BEARISH",
            "wave_sizes": {
                "wave_1": wave_1_size,
                "wave_3": wave_3_size,
                "wave_5": wave_5_size
            }
        }
    
    @staticmethod
    def _calculate_impulse_confidence(w0, w1, w2, w3, w4, w5, is_bullish) -> int:
        """
        حساب الثقة بناءً على الخصائص المثالية:
        - Wave 3 هي الأطول (25 points)
        - Wave 2 retrace 38-62% (20 points)
        - Wave 4 retrace 23-38% (20 points)
        - Wave 5 extension reasonable (15 points)
        - Alternation between waves 2 and 4 (20 points)
        """
        score = 0
        
        wave_1 = abs(w1 - w0)
        wave_2 = abs(w2 - w1)
        wave_3 = abs(w3 - w2)
        wave_4 = abs(w4 - w3)
        wave_5 = abs(w5 - w4)
        
        # 1. Wave 3 is the longest (25 points)
        if wave_3 > wave_1 and wave_3 > wave_5:
            score += 25
            # Bonus if wave 3 is 1.618 times wave 1
            if 1.5 < (wave_3 / wave_1) < 2.8:
                score += 5
        
        # 2. Wave 2 retracement (20 points)
        w2_retrace = wave_2 / wave_1 if wave_1 > 0 else 0
        if 0.38 <= w2_retrace <= 0.62:
            score += 20
        elif 0.25 <= w2_retrace <= 0.75:
            score += 10
        
        # 3. Wave 4 retracement (20 points)
        w4_retrace = wave_4 / wave_3 if wave_3 > 0 else 0
        if 0.23 <= w4_retrace <= 0.38:
            score += 20
        elif 0.15 <= w4_retrace <= 0.50:
            score += 10
        
        # 4. Wave 5 extension (15 points)
        w5_extension = wave_5 / wave_1 if wave_1 > 0 else 0
        if 0.618 <= w5_extension <= 1.618:
            score += 15
        elif 0.5 <= w5_extension <= 2.0:
            score += 8
        
        # 5. Alternation (20 points)
        # Wave 2 and 4 should be different in character
        if abs(w2_retrace - w4_retrace) > 0.15:
            score += 20
        
        return min(score, 100)
    
    @staticmethod
    def validate_corrective_wave(swings: List[Dict]) -> Dict:
        """
        قواعد الموجة التصحيحية (A-B-C):
        
        - عادة 3 موجات
        - B لا تتجاوز بداية A بشكل كبير
        - C غالباً امتداد فيبوناتشي من A
        """
        if len(swings) < 4:
            return {
                "valid": False, 
                "reason": "Need at least 4 swings for ABC",
                "confidence": 0
            }
        
        try:
            w0 = swings[0]['price_at_swing']  # Start
            wA = swings[1]['price_at_swing']  # Wave A end
            wB = swings[2]['price_at_swing']  # Wave B end
            wC = swings[3]['price_at_swing']  # Wave C end
        except (KeyError, IndexError):
            return {"valid": False, "reason": "Missing price data", "confidence": 0}
        
        wave_A = abs(wA - w0)
        wave_B = abs(wB - wA)
        wave_C = abs(wC - wB)
        
        # Wave B shouldn't exceed 138% of A (for zigzag)
        b_retrace = wave_B / wave_A if wave_A > 0 else 0
        
        if b_retrace > 1.38:
            return {
                "valid": False,
                "reason": f"Wave B too large ({b_retrace:.2f}x of A)",
                "confidence": 0
            }
        
        # Calculate confidence
        confidence = ElliottWaveValidator._calculate_corrective_confidence(
            wave_A, wave_B, wave_C, b_retrace
        )
        
        return {
            "valid": True,
            "confidence": confidence,
            "pattern": "CORRECTIVE",
            "subtype": "ZIGZAG" if b_retrace < 0.9 else "FLAT",
            "wave_sizes": {
                "wave_A": wave_A,
                "wave_B": wave_B,
                "wave_C": wave_C
            }
        }
    
    @staticmethod
    def _calculate_corrective_confidence(wave_A, wave_B, wave_C, b_retrace) -> int:
        """
        حساب الثقة في النمط التصحيحي
        """
        score = 0
        
        # 1. Wave B retracement (40 points)
        if 0.50 <= b_retrace <= 0.79:  # Typical zigzag
            score += 40
        elif 0.80 <= b_retrace <= 1.05:  # Flat correction
            score += 35
        elif 0.38 <= b_retrace <= 0.95:
            score += 25
        
        # 2. Wave C extension (40 points)
        c_extension = wave_C / wave_A if wave_A > 0 else 0
        if 0.618 <= c_extension <= 1.618:
            score += 40
        elif 0.5 <= c_extension <= 2.0:
            score += 25
        
        # 3. Overall proportion (20 points)
        if wave_A > 0 and wave_C > 0:
            total_move = wave_A + wave_C
            if total_move > wave_B * 1.5:
                score += 20
        
        return min(score, 100)


# ==============================================================================
# 🧮 SMART WAVE COUNTER
# ==============================================================================
class SmartWaveCounter:
    """
    عد الموجات الذكي بناءً على البنية والقواعد
    """
    
    def __init__(self):
        self.validator = ElliottWaveValidator()
    
    def count_waves(self, swings: List[Dict], context: Dict = None) -> Dict:
        """
        خوارزمية متقدمة للعد:
        1. تحديد الاتجاه الرئيسي
        2. محاولة عد موجات دافعة
        3. محاولة عد موجات تصحيحية
        4. إرجاع الأفضل
        """
        if len(swings) < 4:
            return {
                'pattern': 'DEVELOPING',
                'current_wave': 'Unknown',
                'confidence': 0,
                'reason': 'Insufficient data'
            }
        
        # Try impulse pattern first (5 waves)
        impulse_results = []
        for i in range(len(swings) - 5):
            window = swings[i:i+6]
            validation = self.validator.validate_impulse_wave(window)
            if validation['valid']:
                impulse_results.append({
                    'start_index': i,
                    'validation': validation,
                    'waves': window
                })
        
        # Try corrective pattern (3 waves)
        corrective_results = []
        for i in range(len(swings) - 3):
            window = swings[i:i+4]
            validation = self.validator.validate_corrective_wave(window)
            if validation['valid']:
                corrective_results.append({
                    'start_index': i,
                    'validation': validation,
                    'waves': window
                })
        
        # Choose best match
        best_impulse = max(impulse_results, key=lambda x: x['validation']['confidence']) if impulse_results else None
        best_corrective = max(corrective_results, key=lambda x: x['validation']['confidence']) if corrective_results else None
        
        # Compare and return best
        if best_impulse and best_corrective:
            if best_impulse['validation']['confidence'] > best_corrective['validation']['confidence']:
                return self._format_impulse_result(best_impulse, swings)
            else:
                return self._format_corrective_result(best_corrective, swings)
        elif best_impulse:
            return self._format_impulse_result(best_impulse, swings)
        elif best_corrective:
            return self._format_corrective_result(best_corrective, swings)
        else:
            return {
                'pattern': 'COMPLEX',
                'current_wave': 'Unknown',
                'confidence': 0,
                'reason': 'No valid Elliott pattern found'
            }
    
    def _format_impulse_result(self, result: Dict, all_swings: List[Dict]) -> Dict:
        """
        تنسيق نتيجة الموجة الدافعة
        """
        waves = result['waves']
        start_idx = result['start_index']
        end_idx = start_idx + len(waves) - 1
        
        # Determine current wave
        if end_idx >= len(all_swings) - 1:
            current_wave = "Wave 5 (Ending)"
        elif end_idx >= len(all_swings) - 2:
            current_wave = "Wave 4/5"
        else:
            current_wave = "Wave 5 (Extended)" if len(all_swings) - end_idx > 3 else "Wave 5"
        
        return {
            'pattern': 'IMPULSE',
            'current_wave': current_wave,
            'confidence': result['validation']['confidence'],
            'direction': result['validation']['direction'],
            'wave_count': '1-2-3-4-5',
            'waves_analyzed': waves,
            'validation_details': result['validation']
        }
    
    def _format_corrective_result(self, result: Dict, all_swings: List[Dict]) -> Dict:
        """
        تنسيق نتيجة الموجة التصحيحية
        """
        waves = result['waves']
        start_idx = result['start_index']
        end_idx = start_idx + len(waves) - 1
        
        if end_idx >= len(all_swings) - 1:
            current_wave = "Wave C (Ending)"
        else:
            current_wave = "Wave C"
        
        return {
            'pattern': 'CORRECTIVE',
            'current_wave': current_wave,
            'confidence': result['validation']['confidence'],
            'subtype': result['validation']['subtype'],
            'wave_count': 'A-B-C',
            'waves_analyzed': waves,
            'validation_details': result['validation']
        }


# ==============================================================================
# 📊 WAVE DEGREE ANALYZER
# ==============================================================================
class WaveDegreeAnalyzer:
    """
    تحديد درجة الموجة بدقة محسّنة
    """
    
    DEGREES = [
        ('SUBMICRO', 0, 0.083),        # < 2 hours (in days)
        ('MICRO', 0.083, 1),            # 2 hours to 1 day
        ('SUBMINUETTE', 1, 5),          # 1-5 days
        ('MINUETTE', 5, 13),            # 5-13 days
        ('MINUTE', 13, 34),             # 13-34 days
        ('MINOR', 34, 89),              # 1-3 months
        ('INTERMEDIATE', 89, 233),      # 3-8 months
        ('PRIMARY', 233, 610),          # 8-21 months
        ('CYCLE', 610, 1597),           # 1.5-4 years
        ('SUPERCYCLE', 1597, 4181),     # 4-11 years
    ]
    
    def determine_degree(
        self, 
        swings: List[Dict], 
        df: pd.DataFrame,
        context: Dict = None
    ) -> Dict:
        """
        تحديد الدرجة بناءً على معايير متعددة
        """
        if len(swings) < 2:
            return {'degree': 'UNKNOWN', 'confidence': 0}
        
        # Calculate duration
        first_time = swings[0]['timestamp']
        last_time = swings[-1]['timestamp']
        
        if isinstance(first_time, pd.Timestamp):
            duration = last_time - first_time
            duration_days = duration.total_seconds() / 86400
        else:
            # Fallback: estimate from number of bars
            duration_days = len(df) / 24  # Assume hourly data
        
        # Calculate price movement
        first_price = swings[0]['price_at_swing']
        last_price = swings[-1]['price_at_swing']
        price_movement_pct = abs((last_price - first_price) / first_price) * 100
        
        # Calculate volatility
        volatility = self._calculate_volatility(df)
        
        # Determine degree based on duration
        time_based_degree = self._get_degree_by_duration(duration_days)
        
        # Adjust based on price movement
        adjusted_degree = self._adjust_degree_by_movement(
            time_based_degree, 
            price_movement_pct,
            volatility
        )
        
        # Validate against context
        if context and 'higher_timeframe_degree' in context:
            adjusted_degree = self._validate_against_context(
                adjusted_degree,
                context['higher_timeframe_degree']
            )
        
        # Calculate confidence
        confidence = self._calculate_degree_confidence(
            duration_days,
            price_movement_pct,
            volatility,
            time_based_degree,
            adjusted_degree
        )
        
        return {
            'degree': adjusted_degree,
            'duration_days': round(duration_days, 2),
            'price_movement_pct': round(price_movement_pct, 2),
            'volatility': round(volatility, 4),
            'confidence': confidence,
            'time_based': time_based_degree
        }
    
    def _get_degree_by_duration(self, duration_days: float) -> str:
        """
        تحديد الدرجة حسب المدة الزمنية
        """
        for degree, min_days, max_days in self.DEGREES:
            if min_days <= duration_days < max_days:
                return degree
        
        if duration_days >= self.DEGREES[-1][2]:
            return self.DEGREES[-1][0]
        
        return self.DEGREES[0][0]
    
    def _adjust_degree_by_movement(
        self, 
        base_degree: str,
        price_movement_pct: float,
        volatility: float
    ) -> str:
        """
        تعديل الدرجة بناءً على حجم الحركة والتقلب
        """
        degree_list = [d[0] for d in self.DEGREES]
        current_idx = degree_list.index(base_degree) if base_degree in degree_list else 2
        
        # Large movement = higher degree
        if price_movement_pct > 30 and volatility > 0.05:
            current_idx = min(current_idx + 1, len(degree_list) - 1)
        elif price_movement_pct > 50:
            current_idx = min(current_idx + 2, len(degree_list) - 1)
        
        # Small movement = lower degree
        elif price_movement_pct < 2 and volatility < 0.01:
            current_idx = max(current_idx - 1, 0)
        
        return degree_list[current_idx]
    
    def _validate_against_context(
        self, 
        proposed_degree: str,
        higher_degree: str
    ) -> str:
        """
        التأكد من أن الدرجة أقل من السياق الأكبر
        """
        degree_list = [d[0] for d in self.DEGREES]
        
        if proposed_degree not in degree_list or higher_degree not in degree_list:
            return proposed_degree
        
        proposed_idx = degree_list.index(proposed_degree)
        higher_idx = degree_list.index(higher_degree)
        
        # Must be lower than higher timeframe
        if proposed_idx >= higher_idx:
            # Downgrade by at least 1 level
            return degree_list[max(higher_idx - 1, 0)]
        
        return proposed_degree
    
    def _calculate_volatility(self, df: pd.DataFrame) -> float:
        """
        حساب التقلبات
        """
        if 'close' not in df.columns or len(df) < 2:
            return 0.0
        
        returns = df['close'].pct_change().dropna()
        return returns.std()
    
    def _calculate_degree_confidence(
        self,
        duration_days: float,
        price_movement_pct: float,
        volatility: float,
        time_based: str,
        final: str
    ) -> int:
        """
        حساب الثقة في تحديد الدرجة
        """
        score = 50  # Base score
        
        # Time alignment (30 points)
        if time_based == final:
            score += 30
        elif abs(self._degree_index(time_based) - self._degree_index(final)) == 1:
            score += 20
        else:
            score += 10
        
        # Price movement clarity (20 points)
        if price_movement_pct > 5 and price_movement_pct < 100:
            score += 20
        elif price_movement_pct > 2:
            score += 10
        
        return min(score, 100)
    
    def _degree_index(self, degree: str) -> int:
        """
        الحصول على فهرس الدرجة
        """
        degree_list = [d[0] for d in self.DEGREES]
        return degree_list.index(degree) if degree in degree_list else 0


# ==============================================================================
# 🎯 CONFIDENCE SCORER
# ==============================================================================
class WaveConfidenceScorer:
    """
    نظام شامل لحساب الثقة
    """
    
    @staticmethod
    def calculate_overall_confidence(wave_analysis: Dict, market_state: Dict) -> Dict:
        """
        حساب الثقة الشاملة بناءً على معايير متعددة
        """
        scores = {
            'rules_validation': 0,
            'fibonacci_alignment': 0,
            'momentum_confirmation': 0,
            'volume_confirmation': 0,
            'pattern_clarity': 0
        }
        
        weights = {
            'rules_validation': 0.35,
            'fibonacci_alignment': 0.25,
            'momentum_confirmation': 0.15,
            'volume_confirmation': 0.10,
            'pattern_clarity': 0.15
        }
        
        # 1. Rules validation (35%)
        if wave_analysis.get('pattern') in ['IMPULSE', 'CORRECTIVE']:
            base_confidence = wave_analysis.get('confidence', 0)
            scores['rules_validation'] = base_confidence
        
        # 2. Fibonacci alignment (25%)
        fib_matches = len(wave_analysis.get('fibonacci_confluence', []))
        scores['fibonacci_alignment'] = min(fib_matches * 30, 100)
        
        # 3. Momentum confirmation (15%)
        if market_state:
            momentum = market_state.get('momentum', 'WEAK')
            momentum_score = market_state.get('momentum_score', 0)
            scores['momentum_confirmation'] = min(momentum_score * 500, 100)
        
        # 4. Volume confirmation (10%)
        if market_state and market_state.get('divergence') == 'NONE':
            scores['volume_confirmation'] = 80
        elif market_state:
            scores['volume_confirmation'] = 40
        
        # 5. Pattern clarity (15%)
        if wave_analysis.get('pattern') != 'COMPLEX':
            scores['pattern_clarity'] = 75
        else:
            scores['pattern_clarity'] = 25
        
        # Calculate weighted score
        total_score = sum(scores[k] * weights[k] for k in scores)
        
        # Classify confidence
        if total_score >= 80:
            level = "VERY_HIGH"
        elif total_score >= 65:
            level = "HIGH"
        elif total_score >= 50:
            level = "MEDIUM"
        elif total_score >= 35:
            level = "LOW"
        else:
            level = "VERY_LOW"
        
        return {
            'total_score': round(total_score, 1),
            'level': level,
            'component_scores': scores,
            'weights': weights
        }


# ==============================================================================
# 🌊 MAIN SWINGMACD V13 CLASS
# ==============================================================================
class SwingMACD_v13:
    """
    🌊 SwingMACD v13 (The Sovereign Prophet - Enhanced)

    Complete Elliott Wave Integration:
    - Strict rule validation
    - Smart wave counting
    - Improved degree detection
    - Comprehensive confidence scoring
    - Multi-timeframe awareness

    Still maintains: No Buy/Sell. Only Truth.
    """

    def __init__(self, fast=12, slow=26, signal=9):
        self.fast = fast
        self.slow = slow
        self.signal = signal
        
        # Elliott Wave components
        self.wave_counter = SmartWaveCounter()
        self.degree_analyzer = WaveDegreeAnalyzer()
        self.confidence_scorer = WaveConfidenceScorer()
        
        # Fibonacci ratios
        self.fib_ratios = {
            'wave_2': [0.382, 0.5, 0.618],
            'wave_3': [1.618, 2.618, 4.236],
            'wave_4': [0.236, 0.382, 0.5],
            'wave_5': [0.618, 1.0, 1.618]
        }

    # --------------------------------------------------------------------------
    # ⚡ OPTIMIZED CALCULATIONS (from v12)
    # --------------------------------------------------------------------------
    def calculate(self, df: pd.DataFrame, context: Dict = None) -> List[Dict]:
        """
        Main calculation with enhanced Elliott Wave analysis
        """
        if df.empty or len(df) < max(self.slow, self.signal):
            return []

        # 1️⃣ Calculate MACD
        macd_df = ta.macd(
            df['close'],
            fast=self.fast,
            slow=self.slow,
            signal=self.signal
        )

        if macd_df is None or macd_df.empty:
            return []

        col_macd = macd_df.columns[0]
        col_hist = macd_df.columns[1]
        col_sig = macd_df.columns[2]

        # 2️⃣ Vectorized operations
        macd_values = macd_df[col_macd].fillna(0).values
        hist_values = macd_df[col_hist].fillna(0).values
        signal_values = macd_df[col_sig].fillna(0).values
        
        colors = self._vectorized_colors(hist_values)
        
        # 3️⃣ Detect swings
        swing_highs, swing_lows = self._detect_swings_vectorized(
            df['high'].values,
            df['low'].values,
            hist_values
        )
        
        # 4️⃣ Build results
        timestamps = df.index if isinstance(df.index, pd.DatetimeIndex) else range(len(df))
        
        results = []
        for i in range(len(df)):
            result = {
                "timestamp": timestamps[i] if hasattr(timestamps, '__getitem__') else i,
                "macd": float(macd_values[i]),
                "signal": float(signal_values[i]),
                "histogram": float(hist_values[i]),
                "color": colors[i],
                "swing_type": None,
                "price_at_swing": None,
                "hist_at_swing": None
            }
            
            if i in swing_highs:
                result['swing_type'] = "High Swing"
                result['price_at_swing'] = float(df['high'].iloc[i])
                result['hist_at_swing'] = float(hist_values[i])
            elif i in swing_lows:
                result['swing_type'] = "Low Swing"
                result['price_at_swing'] = float(df['low'].iloc[i])
                result['hist_at_swing'] = float(hist_values[i])
            
            results.append(result)
        
        # 5️⃣ ENHANCED Elliott Wave Analysis
        elliott_analysis = self._analyze_elliott_waves_v13(results, df, context)
        if elliott_analysis:
            results[-1]["elliott_wave"] = elliott_analysis
        
        # 6️⃣ Market context
        market_state = self.derive_market_context(results, df)
        if market_state:
            results[-1]["market_state"] = market_state
        
        return results

    # --------------------------------------------------------------------------
    # 🌊 ENHANCED ELLIOTT WAVE ANALYSIS (V13)
    # --------------------------------------------------------------------------
    def _analyze_elliott_waves_v13(
        self, 
        results: List[Dict], 
        df: pd.DataFrame,
        context: Dict = None
    ) -> Optional[Dict]:
        """
        Enhanced Elliott Wave analysis with strict validation
        """
        if len(results) < 13:
            return None
        
        # Extract swing points
        swings = [r for r in results if r['swing_type'] is not None]
        
        if len(swings) < 4:
            return None
        
        # 1️⃣ Smart wave counting with validation
        wave_count_result = self.wave_counter.count_waves(swings, context)
        
        # 2️⃣ Determine wave degree
        degree_result = self.degree_analyzer.determine_degree(swings, df, context)
        
        # 3️⃣ Check Fibonacci relationships
        fib_confluence = self._check_fibonacci_confluence_v13(
            swings,
            wave_count_result
        )
        
        # 4️⃣ Project next wave
        next_wave_projection = self._project_next_wave_v13(
            swings,
            wave_count_result
        )
        
        # 5️⃣ Calculate overall confidence
        market_state = self.derive_market_context(results, df)
        
        confidence_analysis = self.confidence_scorer.calculate_overall_confidence(
            {
                **wave_count_result,
                'fibonacci_confluence': fib_confluence
            },
            market_state or {}
        )
        
        return {
            "pattern": wave_count_result['pattern'],
            "current_wave": wave_count_result['current_wave'],
            "wave_count": wave_count_result.get('wave_count', 'Unknown'),
            "wave_degree": degree_result['degree'],
            "degree_confidence": degree_result['confidence'],
            "fibonacci_confluence": fib_confluence,
            "next_wave_target": next_wave_projection,
            "pattern_confidence": wave_count_result['confidence'],
            "overall_confidence": confidence_analysis,
            "validation_details": wave_count_result.get('validation_details', {}),
            "direction": wave_count_result.get('direction', 'UNKNOWN')
        }

    def _check_fibonacci_confluence_v13(
        self,
        swings: List[Dict],
        wave_result: Dict
    ) -> List[Dict]:
        """
        Enhanced Fibonacci confluence checking
        """
        if len(swings) < 3:
            return []
        
        confluences = []
        pattern = wave_result.get('pattern', 'UNKNOWN')
        
        if pattern == 'IMPULSE' and len(swings) >= 6:
            # Check Wave 2 retracement
            wave_1_size = abs(swings[1]['price_at_swing'] - swings[0]['price_at_swing'])
            wave_2_retrace = abs(swings[2]['price_at_swing'] - swings[1]['price_at_swing'])
            
            if wave_1_size > 0:
                retrace_ratio = wave_2_retrace / wave_1_size
                
                for fib_level in self.fib_ratios['wave_2']:
                    if abs(retrace_ratio - fib_level) < 0.05:
                        confluences.append({
                            'wave': 'Wave 2',
                            'type': 'RETRACEMENT',
                            'target_ratio': fib_level,
                            'actual_ratio': round(retrace_ratio, 3),
                            'deviation': round(abs(retrace_ratio - fib_level), 3),
                            'confidence': 'HIGH' if abs(retrace_ratio - fib_level) < 0.02 else 'MEDIUM'
                        })
            
            # Check Wave 3 extension
            if len(swings) >= 4:
                wave_3_size = abs(swings[3]['price_at_swing'] - swings[2]['price_at_swing'])
                if wave_1_size > 0:
                    extension_ratio = wave_3_size / wave_1_size
                    
                    for fib_level in self.fib_ratios['wave_3']:
                        if abs(extension_ratio - fib_level) < 0.15:
                            confluences.append({
                                'wave': 'Wave 3',
                                'type': 'EXTENSION',
                                'target_ratio': fib_level,
                                'actual_ratio': round(extension_ratio, 3),
                                'deviation': round(abs(extension_ratio - fib_level), 3),
                                'confidence': 'HIGH' if abs(extension_ratio - fib_level) < 0.05 else 'MEDIUM'
                            })
        
        elif pattern == 'CORRECTIVE' and len(swings) >= 4:
            # Check Wave B retracement
            wave_A_size = abs(swings[1]['price_at_swing'] - swings[0]['price_at_swing'])
            wave_B_retrace = abs(swings[2]['price_at_swing'] - swings[1]['price_at_swing'])
            
            if wave_A_size > 0:
                retrace_ratio = wave_B_retrace / wave_A_size
                
                common_ratios = [0.382, 0.5, 0.618, 0.786]
                for fib_level in common_ratios:
                    if abs(retrace_ratio - fib_level) < 0.08:
                        confluences.append({
                            'wave': 'Wave B',
                            'type': 'RETRACEMENT',
                            'target_ratio': fib_level,
                            'actual_ratio': round(retrace_ratio, 3),
                            'deviation': round(abs(retrace_ratio - fib_level), 3),
                            'confidence': 'HIGH' if abs(retrace_ratio - fib_level) < 0.03 else 'MEDIUM'
                        })
        
        return confluences

    def _project_next_wave_v13(
        self,
        swings: List[Dict],
        wave_result: Dict
    ) -> Optional[Dict]:
        """
        Enhanced next wave projection
        """
        if len(swings) < 3:
            return None
        
        pattern = wave_result.get('pattern', 'UNKNOWN')
        last_swing = swings[-1]['price_at_swing']
        
        if pattern == 'IMPULSE':
            current_wave = wave_result.get('current_wave', '')
            
            if 'Wave 4' in current_wave or 'Wave 5' in current_wave:
                # Project Wave 5 targets
                wave_1_size = abs(swings[1]['price_at_swing'] - swings[0]['price_at_swing'])
                direction = "UP" if swings[-1]['swing_type'] == "Low Swing" else "DOWN"
                
                targets = []
                for ratio in [0.618, 1.0, 1.618]:
                    if direction == "UP":
                        target_price = last_swing + (wave_1_size * ratio)
                    else:
                        target_price = last_swing - (wave_1_size * ratio)
                    
                    targets.append({
                        'ratio': ratio,
                        'price': round(target_price, 2),
                        'probability': 'HIGH' if ratio == 1.0 else 'MEDIUM'
                    })
                
                return {
                    'direction': direction,
                    'wave': 'Wave 5',
                    'targets': targets,
                    'base_price': last_swing,
                    'confidence': wave_result['confidence']
                }
        
        elif pattern == 'CORRECTIVE':
            # Project Wave C targets
            wave_A_size = abs(swings[1]['price_at_swing'] - swings[0]['price_at_swing'])
            direction = "DOWN" if swings[0]['price_at_swing'] < swings[1]['price_at_swing'] else "UP"
            
            targets = []
            for ratio in [1.0, 1.272, 1.618]:
                if direction == "DOWN":
                    target_price = last_swing - (wave_A_size * ratio)
                else:
                    target_price = last_swing + (wave_A_size * ratio)
                
                targets.append({
                    'ratio': ratio,
                    'price': round(target_price, 2),
                    'probability': 'HIGH' if ratio == 1.0 else 'MEDIUM'
                })
            
            return {
                'direction': direction,
                'wave': 'Wave C',
                'targets': targets,
                'base_price': last_swing,
                'confidence': wave_result['confidence']
            }
        
        return None

    # --------------------------------------------------------------------------
    # ⚡ VECTORIZED FUNCTIONS (from v12)
    # --------------------------------------------------------------------------
    @staticmethod
    @jit(nopython=True)
    def _compute_colors_numba(hist_values: np.ndarray) -> np.ndarray:
        n = len(hist_values)
        color_indices = np.zeros(n, dtype=np.int8)
        
        for i in range(1, n):
            h_curr = hist_values[i]
            h_prev = hist_values[i-1]
            
            if h_curr >= 0:
                color_indices[i] = 0 if h_curr >= h_prev else 1
            else:
                color_indices[i] = 2 if h_curr <= h_prev else 3
        
        return color_indices
    
    def _vectorized_colors(self, hist_values: np.ndarray) -> List[str]:
        color_map = {
            0: "#26a69a",
            1: "#b2dfdb",
            2: "#ef5350",
            3: "#ffcdd2"
        }
        
        indices = self._compute_colors_numba(hist_values)
        return [color_map[idx] for idx in indices]

    def _detect_swings_vectorized(
        self, 
        highs: np.ndarray, 
        lows: np.ndarray, 
        hist: np.ndarray
    ) -> Tuple[set, set]:
        swing_highs = set()
        swing_lows = set()
        
        is_positive = hist >= 0
        zone_changes = np.diff(is_positive.astype(int))
        
        zone_starts = np.where(np.abs(zone_changes) > 0)[0] + 1
        zone_starts = np.concatenate([[0], zone_starts, [len(hist)]])
        
        for i in range(len(zone_starts) - 1):
            start = zone_starts[i]
            end = zone_starts[i + 1]
            
            if start >= end:
                continue
            
            zone_is_positive = is_positive[start]
            
            if zone_is_positive:
                max_idx = start + np.argmax(highs[start:end])
                swing_highs.add(max_idx)
            else:
                min_idx = start + np.argmin(lows[start:end])
                swing_lows.add(min_idx)
        
        return swing_highs, swing_lows

    # --------------------------------------------------------------------------
    # 🧠 MARKET CONTEXT (Enhanced from v12)
    # --------------------------------------------------------------------------
    def derive_market_context(
        self, 
        results: List[Dict], 
        df: pd.DataFrame,
        lookback: int = 5
    ) -> Optional[Dict]:
        if len(results) < lookback:
            return None

        recent = results[-lookback:]
        last = recent[-1]
        prev = recent[-2]

        trend = "BULLISH" if last["macd"] > last["signal"] else "BEARISH"
        trend_strength = abs(last["macd"] - last["signal"])
        trend_strength_pct = (trend_strength / abs(last["signal"])) * 100 if last["signal"] != 0 else 0

        hist_array = np.array([r["histogram"] for r in recent])
        momentum_acceleration = np.diff(hist_array)
        
        if len(momentum_acceleration) > 0:
            momentum = "STRONG" if momentum_acceleration[-1] > 0 else "WEAK"
            momentum_score = float(np.mean(np.abs(momentum_acceleration)))
        else:
            momentum = "NEUTRAL"
            momentum_score = 0.0

        if last["color"] == prev["color"] and abs(last["histogram"]) > abs(prev["histogram"]):
            wave = "IMPULSE"
        elif last["color"] != prev["color"]:
            wave = "TRANSITION"
        elif abs(last["histogram"]) < abs(prev["histogram"]):
            wave = "CORRECTION"
        else:
            wave = "FLAT"

        bars_since_change = 0
        last_color = last["color"]
        for r in reversed(recent[:-1]):
            if r["color"] == last_color:
                bars_since_change += 1
            else:
                break

        if bars_since_change < 2:
            market_intent = "TRANSITION"
        elif wave == "IMPULSE" and momentum == "STRONG" and trend_strength_pct > 5:
            market_intent = "STRONG_TREND"
        elif wave == "IMPULSE" and momentum == "STRONG":
            market_intent = "TREND_CONTINUATION"
        elif wave == "CORRECTION" and bars_since_change > 3:
            market_intent = "DEEP_CORRECTION"
        elif wave == "CORRECTION":
            market_intent = "CORRECTION"
        elif wave == "FLAT":
            market_intent = "RANGE"
        else:
            market_intent = "CONSOLIDATION"

        divergence = "NONE"
        if 'volume' in df.columns and len(df) >= lookback:
            price_change = df['close'].iloc[-1] - df['close'].iloc[-lookback]
            volume_trend = df['volume'].iloc[-3:].mean() / df['volume'].iloc[-lookback:-3].mean()
            
            if price_change > 0 and volume_trend < 0.8:
                divergence = "BEARISH_DIVERGENCE"
            elif price_change < 0 and volume_trend < 0.8:
                divergence = "BULLISH_DIVERGENCE"

        return {
            "trend": trend,
            "trend_strength_pct": round(trend_strength_pct, 2),
            "wave": wave,
            "momentum": momentum,
            "momentum_score": round(momentum_score, 4),
            "bars_since_change": bars_since_change,
            "market_intent": market_intent,
            "divergence": divergence,
            "version": 13
        }


# ==============================================================================
# 🎯 USAGE EXAMPLE
# ==============================================================================
if __name__ == "__main__":
    # Create sample data
    dates = pd.date_range('2024-01-01', periods=500, freq='1H')
    np.random.seed(42)
    
    # Simulate Elliott Wave pattern
    price_changes = []
    price_changes.extend(np.random.randn(100) * 0.3 + 0.5)   # Wave 1
    price_changes.extend(np.random.randn(50) * 0.2 - 0.3)    # Wave 2
    price_changes.extend(np.random.randn(150) * 0.4 + 0.7)   # Wave 3
    price_changes.extend(np.random.randn(40) * 0.15 - 0.2)   # Wave 4
    price_changes.extend(np.random.randn(100) * 0.3 + 0.4)   # Wave 5
    price_changes.extend(np.random.randn(60) * 0.3)          # Noise
    
    closes = 100 + np.cumsum(price_changes[:500])
    
    df = pd.DataFrame({
        'close': closes,
        'high': closes + np.abs(np.random.randn(500) * 0.3),
        'low': closes - np.abs(np.random.randn(500) * 0.3),
        'volume': np.random.randint(1000, 10000, 500)
    }, index=dates)
    
    # Run analysis
    analyzer = SwingMACD_v13()
    results = analyzer.calculate(df)
    
    # Display results
    if results:
        last = results[-1]
        print("\n🌊 SwingMACD v13 - Enhanced Analysis")
        print("="*70)
        print(f"MACD: {last['macd']:.4f}")
        print(f"Signal: {last['signal']:.4f}")
        print(f"Histogram: {last['histogram']:.4f}")
        
        if 'elliott_wave' in last:
            print("\n🌊 Elliott Wave Analysis (ENHANCED):")
            ew = last['elliott_wave']
            print(f"  Pattern: {ew['pattern']}")
            print(f"  Current Wave: {ew['current_wave']}")
            print(f"  Wave Count: {ew.get('wave_count', 'N/A')}")
            print(f"  Degree: {ew['wave_degree']}")
            print(f"  Direction: {ew.get('direction', 'N/A')}")
            print(f"  Pattern Confidence: {ew['pattern_confidence']}%")
            
            if 'overall_confidence' in ew:
                conf = ew['overall_confidence']
                print(f"\n  📊 Overall Confidence: {conf['level']} ({conf['total_score']}%)")
                print(f"     Components:")
                for key, value in conf['component_scores'].items():
                    print(f"       - {key}: {value:.1f}")
            
            if ew['fibonacci_confluence']:
                print(f"\n  📐 Fibonacci Confluences:")
                for fib in ew['fibonacci_confluence']:
                    print(f"     {fib['wave']} ({fib['type']}): {fib['target_ratio']} "
                          f"(actual: {fib['actual_ratio']}) - {fib['confidence']}")
            
            if ew['next_wave_target']:
                target = ew['next_wave_target']
                print(f"\n  🎯 Next Wave Projection ({target['wave']}):")
                print(f"     Direction: {target['direction']}")
                print(f"     From: ${target['base_price']:.2f}")
                for t in target['targets']:
                    print(f"        {t['ratio']}x → ${t['price']:.2f} ({t['probability']})")
        
        if 'market_state' in last:
            print("\n📊 Market State:")
            state = last['market_state']
            print(f"  Trend: {state['trend']} (strength: {state['trend_strength_pct']}%)")
            print(f"  Intent: {state['market_intent']}")
            print(f"  Momentum: {state['momentum']}")
