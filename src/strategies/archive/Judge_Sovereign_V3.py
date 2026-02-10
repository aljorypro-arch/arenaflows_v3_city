import asyncio
from typing import Any, Dict, Optional, List
from datetime import datetime as dt, timedelta
import numpy as np

# 🏰 IMPORTS (JOKERS ONLY)
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10  # The Joker

# ==============================================================================
# 🌊 CLASS 1: SWING WAVES V3 (The Structure Hunter)
# Copied from V1 'SwingWaves.py'
# ==============================================================================
class SwingWaves_V3(SwingMACD_v10):
    """
    🌊 SwingWaves V3 (The Wave Reader - Embedded)
    Inherits ALL math from SwingMACD_v10.
    """
    def analyze_structure(self, df):
        # 1️⃣ Ask the Father (v10) for the base map
        results = super().calculate(df)
        
        if not results:
            return []

        # 2️⃣ Extract Valid Swings (The Anchors)
        swings = [
            (i, r) for i, r in enumerate(results) 
            if r.get('swing_type') is not None
        ]

        if len(swings) < 2:
            return results 

        # 3️⃣ Analyze the Last Completed Wave
        last_swing_idx, last_swing = swings[-1]
        prev_swing_idx, prev_swing = swings[-2]

        wave_height_price = abs(last_swing['price_at_swing'] - prev_swing['price_at_swing'])
        wave_height_hist  = abs(last_swing['hist_at_swing']) 
        
        current_idx = len(results) - 1
        
        # 4️⃣ Classify Current Market Phase (Live Analysis)
        current_hist = results[-1]['histogram']
        current_trend = results[-1].get('market_state', {}).get('trend', 'UNKNOWN')
        
        # --- LOGIC CORE: Impulse vs Correction (V1 Logic) ---
        if abs(current_hist) > abs(last_swing['hist_at_swing']):
            market_structure = "IMPULSE_EXTENSION"
            expected_next = "WAIT_FOR_PEAK"
            
        elif abs(current_hist) < abs(last_swing['hist_at_swing']) * 0.5:
            market_structure = "POTENTIAL_CORRECTION"
            expected_next = "PREPARE_FOR_ENTRY"
            
        else:
            market_structure = "DEVELOPING"
            expected_next = "WATCH"

        # 5️⃣ Inject this advanced wisdom into the final result
        results[-1]['wave_analysis'] = {
            "last_swing_type": last_swing['swing_type'],
            "last_wave_energy": "HIGH" if wave_height_hist > 0.5 else "LOW",
            "structure": market_structure,
            "next_move_hint": expected_next,
            "description": f"Wave Energy: {wave_height_hist:.4f} | Structure: {market_structure}"
        }

        return results

    def get_retracement_level(self, high, low, current):
        range_span = high - low
        if range_span == 0: return 0
        dist = abs(current - low) if current < high else abs(high - current)
        return dist / range_span

# ==============================================================================
# 💎 CLASS 2: SWING SOVEREIGN CORRECTION V3 (The Sniper)
# Copied from V1 'SwingSovereignCorrection.py'
# ==============================================================================
class SwingSovereignCorrection_V3(SwingWaves_V3):
    """
    💎 SwingSovereignCorrection V3 (The Correction Sniper - Embedded)
    Specializes in measuring the GEOMETRY of corrections (A-B-C).
    """

    def detect_correction_pattern(self, df):
        # 1. Get Base Analysis
        results = super().analyze_structure(df)
        if not results: return []
        
        # 2. Extract Key Swings
        swings = [r for r in results if r.get('swing_type') is not None]
        if len(swings) < 3:
            return results
            
        # Sequence: ... [Origin] -> [A] -> [B] -> [Current Price C?]
        swing_B = swings[-1]
        swing_A = swings[-2]
        swing_Origin = swings[-3] 
        
        # Coordinates
        price_Origin = swing_Origin['price_at_swing']
        price_A = swing_A['price_at_swing']
        price_B = swing_B['price_at_swing']
        
        # 3. Measurement (The Ruler)
        height_A = abs(price_Origin - price_A)
        retracement_B = abs(price_B - price_A) / height_A if height_A > 0 else 0
        current_price = results[-1]['macd'] 
        
        pattern_type = "UNCLEAR"
        confidence = "LOW"
        micro_pattern = "NONE"
        structure_type = "UNKNOWN"
        
        # 4. Classification Logic (SYMMETRIC: BULLISH & BEARISH)
        is_bullish_context = (price_Origin > price_A) 
        is_bearish_context = (price_Origin < price_A) 

        # Basic Swing Check
        valid_bullish = (swing_Origin['swing_type'] == "High Swing" and swing_A['swing_type'] == "Low Swing" and is_bullish_context)
        valid_bearish = (swing_Origin['swing_type'] == "Low Swing" and swing_A['swing_type'] == "High Swing" and is_bearish_context)

        if valid_bullish or valid_bearish:
            
            # --- Check Wave B (The Trap) ---
            if 0.90 <= retracement_B <= 1.05:
                b_type = "REGULAR"
            elif retracement_B > 1.05:
                b_type = "EXPANDED" 
            elif 0.618 <= retracement_B < 0.90:
                b_type = "CONTRACTING" 
            else:
                b_type = "WEAK_OR_INVALID"

            # --- Structural Analysis ---
            hist_A = swing_A.get('hist_at_swing', 0)
            hist_current = results[-1]['histogram']
            
            price_extreme = False
            if is_bullish_context:
                 if current_price < price_A: price_extreme = True 
            else:
                 if current_price > price_A: price_extreme = True 
                
            if price_extreme:
                divergence = False
                if abs(hist_current) < abs(hist_A):
                    divergence = True
                    
                if divergence:
                    structure_type = "ABC_ZIGZAG_DIVERGENCE"
                else:
                    structure_type = "WXY_COMPLEX_NO_DIV"
            else:
                structure_type = "DEVELOPING_FLAT"

            # --- Micro-Structure Validation (W or M) ---
            micro_pattern = "NONE"
            if len(results) > 15:
                micro_window = results[-15:]
                hists = [r['histogram'] for r in micro_window]
                
                if is_bullish_context:
                    # Find Troughs
                    troughs = []
                    for i in range(1, len(hists)-1):
                        if hists[i] < 0 and hists[i] < hists[i-1] and hists[i] < hists[i+1]:
                            troughs.append((i, hists[i]))
                    
                    if len(troughs) >= 2:
                        t1, t2 = troughs[-2], troughs[-1]
                        if t2[1] > t1[1] and (t2[0] - t1[0]) >= 2: 
                             if hists[-1] > t2[1]: 
                                micro_pattern = f"MICRO_W_DIVERGENCE"

                else: # Bearish Context
                    # Find Peaks
                    peaks = []
                    for i in range(1, len(hists)-1):
                        if hists[i] > 0 and hists[i] > hists[i-1] and hists[i] > hists[i+1]:
                            peaks.append((i, hists[i]))

                    if len(peaks) >= 2:
                        p1, p2 = peaks[-2], peaks[-1]
                        if p2[1] < p1[1] and (p2[0] - p1[0]) >= 2: 
                             if hists[-1] < p2[1]: 
                                micro_pattern = f"MICRO_M_DIVERGENCE"

            # ⚡ OVERRIDE: The Trick
            if ("MICRO_W" in micro_pattern and is_bullish_context) or ("MICRO_M" in micro_pattern and is_bearish_context):
                 if b_type != "EXPANDED":
                      pattern_type = f"MICRO_REVERSAL_DETECTED"
                      confidence = "SNIPER"
            
            # Distance from B to Current
            len_C_current = abs(price_B - current_price) 
            ratio_C_to_A = len_C_current / height_A if height_A > 0 else 0
            
            if b_type == "REGULAR":
                if 0.95 <= ratio_C_to_A <= 1.05:
                    pattern_type = "REGULAR_FLAT_COMPLETE"
                    confidence = "HIGH"
            elif b_type == "EXPANDED":
                if ratio_C_to_A > 1.0: 
                     pattern_type = "EXPANDED_FLAT_TARGETING_LIQUIDITY"
                     confidence = "MEDIUM"
            elif b_type == "CONTRACTING":
                if 0.618 <= ratio_C_to_A <= 0.8:
                    pattern_type = "RUNNING_FLAT"
                    confidence = "HIGHEST"
            
            # --- Fractal Count ---
            sub_wave_count = 0
            idx_b = -1
            for i in range(len(results)-1, -1, -1):
                if results[i]['price_at_swing'] == price_B and results[i]['hist_at_swing'] == swing_B['hist_at_swing']:
                    idx_b = i
                    break
            
            if idx_b != -1 and idx_b < len(results) - 3:
                c_leg_segment = results[idx_b:]
                sub_wave_count = self._count_fractal_waves(c_leg_segment)

            # --- Volume Climax ---
            volume_exhausted = False
            if idx_b != -1:
                volumes = [r['volume'] for r in results[idx_b:]]
                if len(volumes) > 5:
                    avg_vol = np.mean(volumes[:-3])
                    last_vol = volumes[-1]
                    if last_vol < avg_vol * 0.7:
                        volume_exhausted = True

            # --- Time Rhythm ---
            duration_A = swing_A.get('bars_since_pivot', 0) 
            idx_origin = -1
            idx_a = -1
            for i, r in enumerate(results):
                if r['price_at_swing'] == price_Origin: idx_origin = i
                if r['price_at_swing'] == price_A: idx_a = i
            
            bars_A = idx_a - idx_origin if (idx_a != -1 and idx_origin != -1) else 0
            bars_C = len(results) - 1 - idx_b if idx_b != -1 else 0
            
            time_ratio = bars_C / bars_A if bars_A > 0 else 0
            time_validated = (0.618 <= time_ratio <= 1.618)

            # 5. Injection
            final_signal = "WAITING_FOR_C"
            
            trigger_conditions = []
            if "COMPLETE" in pattern_type or "RUNNING" in pattern_type: trigger_conditions.append("PATTERN")
            if "MICRO_W" in micro_pattern: trigger_conditions.append("MICRO_W")
            if sub_wave_count >= 5: trigger_conditions.append("WAVES_5")
            if volume_exhausted: trigger_conditions.append("VOL_EXHAUST")
            if time_validated: trigger_conditions.append("TIME_RHYTHM")
            
            # Guard
            depth_anchor_passed = (ratio_C_to_A >= 0.618)
            if depth_anchor_passed: trigger_conditions.append("DEPTH_ANCHOR")

            # 🔥 ZERO REVERSE
            zero_reverse_detected = False
            if "MICRO_W" in micro_pattern or "MICRO_M" in micro_pattern:
                 hist_now = results[-1]['histogram']
                 if abs(hist_now) > abs(results[-2]['histogram']) * 1.5: 
                      zero_reverse_detected = True
                      trigger_conditions.append("ZERO_REVERSE")

            override_active = zero_reverse_detected and ("MICRO_W" in trigger_conditions or b_type == "EXPANDED")
            
            if depth_anchor_passed or override_active:
                if "PATTERN" in trigger_conditions or ("MICRO_W" in trigger_conditions and "VOL_EXHAUST" in trigger_conditions) or override_active:
                     final_signal = "PREPARE_IMPULSE"
                     confidence = "SOVEREIGN"
                     if override_active:
                         pattern_type += " | ⚡ ZERO_REVERSE"
                         confidence = "SOVEREIGN_OVERRIDE"
            else:
                 final_signal = "WAITING_FOR_DEPTH"

            results[-1]['correction_analysis'] = {
                "origin_price": price_Origin,
                "b_retracement_pct": round(retracement_B * 100, 1),
                "flat_type": pattern_type,
                "structure": structure_type,
                "micro_pattern": micro_pattern,
                "sub_waves": sub_wave_count,
                "vol_status": "EXHAUSTED" if volume_exhausted else "ACTIVE",
                "time_ratio": round(time_ratio, 2),
                "c_depth_ratio": round(ratio_C_to_A, 2),
                "signal": final_signal
            }
        
        return results

    def _count_fractal_waves(self, segment):
        # Fallback: Histogram Fractals
        if len(segment) < 3: return 0
        pivots = 0
        hists = [r['histogram'] for r in segment]
        for i in range(1, len(hists)-1):
            curr = hists[i]
            prev = hists[i-1]
            next_val = hists[i+1]
            is_peak = (curr > prev and curr > next_val and curr > 0)
            is_valley = (curr < prev and curr < next_val and curr < 0)
            if is_peak or is_valley: pivots += 1
        return pivots

# ==============================================================================
# ⚔️ CLASS 3: JUDGE SOVEREIGN V3 (The Monolith Commander)
# Copied from V1 'Judge_SovereignCycle.py'
# Uses LOCAL V3 classes instead of imports
# ==============================================================================
class Judge_Sovereign_V3(BaseAgent):
    """
    ⚔️ Judge Sovereign V3 (The Monolith)
    Hybrid of V1 Logic + V2 Features.
    Self-Contained.
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        
        # ⏳ Initialize Chronos Gate
        from src.agents.chronos_v3 import ChronosGate_V3
        self.chronos = ChronosGate_V3()
        
        self.logger.info(f'[Judge_Sovereign_V3] MONOLITH READY | ⏳ Chronos Active')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 100:
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Check Position
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size > 0)
            
            # 🕒 CHRONOS GATE V3 (TIME SOVEREIGNTY)
            # We check time strictly using simulation time.
            if not is_in_trade:
                last_ts = df['timestamp'].iloc[-1]
                sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
                chronos_status = self.chronos.check_access(sim_time)
                if chronos_status['status'] == "CLOSED":
                    return await self.can_i_vote({
                        'direction': 'WAIT', 
                        'confidence': 0, 
                        'comment': f"⛔ CHRONOS LOCKED: {chronos_status['reason']} (Wait for London/NY)",
                        'source': 'CHRONOS_V3'
                    }, symbol)
            
            # Experts (Internal Classes)
            # Both derive from each other, so we can use the most advanced one (Sniper) 
            # for both tasks (polymorphism), or instantiate separately if we want strict sep.
            # SwingSovereignCorrection_V3 inherits SwingWaves_V3, so it has .analyze_structure too.
            # To match V1 exactly where we initialized two separate instances:
            wave_reader = SwingWaves_V3()      
            sniper = SwingSovereignCorrection_V3() 
            
            # 3. DECISION MATRIX
            
            if is_in_trade:
                # --- PHASE 2: RIDING (Management) ---
                results = wave_reader.analyze_structure(df)
                if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                analysis = results[-1].get('wave_analysis', {})
                structure = analysis.get('structure', 'UNKNOWN')
                hint = analysis.get('next_move_hint', 'WATCH')
                current_trend = results[-1].get('market_state', {}).get('trend', 'UNKNOWN')
                
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"Thinking... | Struct: {structure} | Hint: {hint} | Trend: {current_trend}",
                    'source': 'SOVEREIGN_V3_MGMT'
                }
                
                if structure == "IMPULSE_EXTENSION":
                    verdict['comment'] = f"🏇 RIDING: Strong Impulse ({current_trend}) | Energy: High"
                
                elif structure == "POTENTIAL_CORRECTION" or hint == "PREPARE_FOR_ENTRY":
                    verdict['direction'] = "EXIT"
                    verdict['confidence'] = 1.0
                    verdict['comment'] = f"💰 EXIT NOW: Logic ended ({structure})"
                
                # INJECT WAVE DEBUG DATA (FROM V2 FEATURE)
                # Need to reconstruct wave debug info from 'results'
                # V1 Management didn't produce 'debug_waves' key usually, but V2 did.
                # To bring V2 Visualization, we add it here.
                # We can use the 'wave_analysis' we just got.
                verdict['debug_waves'] = {
                    "flat_type": "MANAGEMENT_WAVE",
                    "structure": structure,
                    "sub_waves": 0,
                    "signal": verdict['direction'],
                    "trend": current_trend
                }

                return await self.can_i_vote(verdict, symbol)

            else:
                # --- PHASE 1: HUNTING (Entry) ---
                results = sniper.detect_correction_pattern(df)
                if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                ctx = results[-1].get('market_state', {})
                correction_data = results[-1].get('correction_analysis', {})
                
                trend = ctx.get('trend', 'UNKNOWN')
                flat_type = correction_data.get('flat_type', 'UNCLEAR')
                signal = correction_data.get('signal', 'WAITING')
                
                b_retracement = correction_data.get('b_retracement_pct', 0)
                origin_p = correction_data.get('origin_price', 0)
                structure_analysis = correction_data.get('structure', 'UNKNOWN')
                sub_waves = correction_data.get('sub_waves', 0)
                
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"👁️ SCANNING: {flat_type} | Struct: {structure_analysis} (B={b_retracement}%) | Waves: {sub_waves} | Trend: {trend}",
                    'source': 'SOVEREIGN_V3_ENTRY',
                    'debug_waves': {
                        "flat_type": flat_type,
                        "structure": structure_analysis,
                        "sub_waves": sub_waves,
                        "b_retracement": b_retracement,
                        "origin_price": origin_p,
                        "signal": signal,
                        "trend": trend,
                        "pattern_type": flat_type
                    }
                }
                
                # ENTRY LOGIC
                if signal == "PREPARE_IMPULSE":
                    is_override = (results[-1].get('correction_analysis', {}).get('flat_type', '')).find("ZERO_REVERSE") != -1
                    
                    if trend == "BULLISH":
                        verdict['direction'] = "LONG"
                        verdict['confidence'] = 99.0 if is_override else 95.0
                        if is_override:
                             verdict['comment'] = f"⚡ SNIPER ZERO REVERSE: Momentum Override"
                        else:
                             verdict['comment'] = f"🎯 SNIPER LONG: {flat_type} Complete"
                             
                    elif trend == "BEARISH":
                        verdict['direction'] = "SHORT"
                        verdict['confidence'] = 99.0 if is_override else 95.0
                        if is_override:
                             verdict['comment'] = f"⚡ SNIPER ZERO REVERSE: Momentum Override"
                        else:
                             verdict['comment'] = f"🎯 SNIPER SHORT: {flat_type} Complete"
                else:
                    if b_retracement > 0:
                        verdict['comment'] += f" | Waiting for C (Signal: {signal})"
                
                return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"V3 Cycle Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
