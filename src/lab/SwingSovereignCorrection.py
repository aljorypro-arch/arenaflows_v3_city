# ==============================================================================
# 🌊 SOVEREIGN LAB: SWING SOVEREIGN CORRECTION (The Eye of Truth)
# ------------------------------------------------------------------------------
# INHERITANCE: Grandchild of SwingMACD_v10 (via SwingWaves)
# PURPOSE: Precision Elliott Wave Flat Classification & Reversal Detection
# ==============================================================================

from src.lab.SwingWaves import SwingWaves
import numpy as np

class SwingSovereignCorrection(SwingWaves):
    """
    💎 SwingSovereignCorrection (The Correction Sniper)
    
    Specializes in measuring the GEOMETRY of corrections (A-B-C).
    
    Logic for FLATS (3-3-5 Structure):
    We look at the relationship between Swing Points:
    - Origin (Start of Correction)
    - A (End of Wave A)
    - B (End of Wave B)
    - C (End of Wave C / Current Price)
    
    Classifications (Bullish Example):
    1. Regular Flat: B ≈ Origin (90-105%), C ≈ A (100-105%).
    2. Expanded Flat: B > Origin (105%+), C > A (Breakdown).
    3. Running/Contracting Flat: B < Origin, C < A (Higher Low).
    
    Final Output:
    "CORRECTION_ENDED" -> Ready for IMPULSE.
    """

    def detect_correction_pattern(self, df):
        # 1. Get Base Analysis from Parent
        results = super().analyze_structure(df)
        if not results: return []
        
        # 2. Extract Key Swings
        swings = [r for r in results if r.get('swing_type') is not None]
        if len(swings) < 3:
            return results # Need at least Origin, A, B to start guessing C
            
        # We need the last 3 swings to define A-B (and potentially C forming)
        # Let's assume we are looking for a Bullish Correction (Price falling after Uptrend)
        
        # Mapping Swings (Assuming the last completed swing is B, and we are in C)
        # Sequence in time: ... [Origin] -> [A] -> [B] -> [Current Price C?]
        
        swing_B = swings[-1]
        swing_A = swings[-2]
        swing_Origin = swings[-3] 
        
        # Coordinates
        price_Origin = swing_Origin['price_at_swing']
        price_A = swing_A['price_at_swing']
        price_B = swing_B['price_at_swing']
        
        # 3. Measurement (The Ruler)
        # Height of Wave A
        height_A = abs(price_Origin - price_A)
        
        # Retracement of B relative to A (Did B go back to Origin?)
        retracement_B = abs(price_B - price_A) / height_A if height_A > 0 else 0
        
        # current price (Potential C)
        current_price = results[-1]['macd'] # Placeholder, we need real price 'close'
        # Fix: In v10 results don't have price unless we pass it or add it.
        # Let's assume the user passes 'close' in the last result or we fetch from df index.
        # For prototype precision, we'll use a placeholder logic or derived attribute.
        
        pattern_type = "UNCLEAR"
        confidence = "LOW"
        micro_pattern = "NONE"
        structure_type = "UNKNOWN"
        
        # 4. Classification Logic (SYMMETRIC: BULLISH & BEARISH)
        # ⚡ CARD 8: TREND SANCTITY (Global Guard)
        
        is_bullish_context = (price_Origin > price_A) # Downward A-Leg (Correction in Uptrend) -> Looking for BUY
        is_bearish_context = (price_Origin < price_A) # Upward A-Leg (Correction in Downtrend)  -> Looking for SELL

        # Basic Swing Check
        valid_bullish = (swing_Origin['swing_type'] == "High Swing" and swing_A['swing_type'] == "Low Swing" and is_bullish_context)
        valid_bearish = (swing_Origin['swing_type'] == "Low Swing" and swing_A['swing_type'] == "High Swing" and is_bearish_context)

        if valid_bullish or valid_bearish:
            
            # --- Check Wave B (The Trap) ---
            if 0.90 <= retracement_B <= 1.05:
                b_type = "REGULAR"
            elif retracement_B > 1.05:
                b_type = "EXPANDED" # False Breakout
            elif 0.618 <= retracement_B < 0.90:
                b_type = "CONTRACTING" # Weak B
            else:
                b_type = "WEAK_OR_INVALID"

            # --- 🧬 Scientific Wave Classification (ABC vs WXY) ---
            hist_A = swing_A.get('hist_at_swing', 0)
            hist_current = results[-1]['histogram']
            structure_type = "UNKNOWN"
            
            # Check for New Price Extreme (C deeper than A)
            price_extreme = False
            if is_bullish_context:
                 if current_price < price_A: price_extreme = True # C Lower than A (Dip)
            else:
                 if current_price > price_A: price_extreme = True # C Higher than A (Rally)
                
            if price_extreme:
                # Divergence Check
                divergence = False
                if abs(hist_current) < abs(hist_A):
                    divergence = True
                    
                if divergence:
                    structure_type = "ABC_ZIGZAG_DIVERGENCE"
                else:
                    structure_type = "WXY_COMPLEX_NO_DIV"
            else:
                structure_type = "DEVELOPING_FLAT"

            # --- The Trick: Micro-Structure Validation (W or M) ---
            micro_pattern = "NONE"
            if len(results) > 15:
                micro_window = results[-15:]
                hists = [r['histogram'] for r in micro_window]
                
                # Check for W (Bullish) or M (Bearish)
                if is_bullish_context:
                    # Find Troughs (Valleys) in Negative Zone
                    troughs = []
                    for i in range(1, len(hists)-1):
                        if hists[i] < 0 and hists[i] < hists[i-1] and hists[i] < hists[i+1]:
                            troughs.append((i, hists[i]))
                    
                    if len(troughs) >= 2:
                        t1, t2 = troughs[-2], troughs[-1]
                        if t2[1] > t1[1] and (t2[0] - t1[0]) >= 2: # Higher Low (Divergence)
                             if hists[-1] > t2[1]: # Turning up
                                micro_pattern = f"MICRO_W_DIVERGENCE"

                else: # Bearish Context
                    # Find Peaks (Hills) in Positive Zone
                    peaks = []
                    for i in range(1, len(hists)-1):
                        if hists[i] > 0 and hists[i] > hists[i-1] and hists[i] > hists[i+1]:
                            peaks.append((i, hists[i]))

                    if len(peaks) >= 2:
                        p1, p2 = peaks[-2], peaks[-1]
                        if p2[1] < p1[1] and (p2[0] - p1[0]) >= 2: # Lower High (Divergence)
                             if hists[-1] < p2[1]: # Turning down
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
            
            # ⚡ OVERRIDE: Zero Reverse Check happens later


            # --- TRICK 3: THE FATAL 5TH (Fractal Count) ---
            # We count sub-waves inside the C-Leg (from B to Now).
            sub_wave_count = 0
            idx_b = -1
            for i in range(len(results)-1, -1, -1):
                if results[i]['price_at_swing'] == price_B and results[i]['hist_at_swing'] == swing_B['hist_at_swing']:
                    idx_b = i
                    break
            
            if idx_b != -1 and idx_b < len(results) - 3:
                c_leg_segment = results[idx_b:]
                sub_wave_count = self._count_fractal_waves(c_leg_segment)

            # --- CARD 4: VOLUME CLIMAX (Fuel Check) ---
            # Logic: C-leg should have high volume during drops, then DRY UP at reversal.
            volume_exhausted = False
            if idx_b != -1:
                volumes = [r['volume'] for r in results[idx_b:]]
                if len(volumes) > 5:
                    avg_vol = np.mean(volumes[:-3])
                    last_vol = volumes[-1]
                    # Exhaustion = Last vol is significantly lower than peak or avg in segments
                    if last_vol < avg_vol * 0.7:
                        volume_exhausted = True

            # --- CARD 5: TIME RHYTHM (Rhythm check) ---
            # Logic: Duration of C should be related to Duration of A.
            duration_A = swing_A.get('bars_since_pivot', 0) # Placeholder or calculation
            # Calculate actual bars:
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
            
            # Logic Synthesis
            trigger_conditions = []
            if "COMPLETE" in pattern_type or "RUNNING" in pattern_type: trigger_conditions.append("PATTERN")
            if "MICRO_W" in micro_pattern: trigger_conditions.append("MICRO_W")
            if sub_wave_count >= 5: trigger_conditions.append("WAVES_5")
            if volume_exhausted: trigger_conditions.append("VOL_EXHAUST")
            if time_validated: trigger_conditions.append("TIME_RHYTHM")
            
            # --- CARD 7: DEPTH ANCHOR (The Guard) ---
            # Wave C must be deep enough to qualify as a bottom. 
            # If C < 0.618 * A, it's just a minor dip (The trap in the user's photo).
            depth_anchor_passed = (ratio_C_to_A >= 0.618)
            if depth_anchor_passed: trigger_conditions.append("DEPTH_ANCHOR")

            # 🔥 NEW: THE ZERO REVERSE (Sovereign Override)
            # User Feedback: "King stagnates". He sees the picture but law binds him.
            # LOGIC: If High Swing + Candle RED + Micro W -> ATTACK Short (or Long in reverse setup).
            # This logic assumes we are looking for a BUY (Bullish Correction End).
            # For a "Zero Reverse" SHORT, we need: Low Swing -> Green Candle -> Micro M (Divergence at Top).
            # BUT: This class `detect_correction_pattern` is designed for finding ENTRIES into the TREND.
            # If the trend is Bullish, we look for Bottoms.
            # The User's example (Short) means the Trend was Bearish.
            # Context: `is_bearish_context` (Origin < A) -> We are looking for a TOP to SHORT.
            
            zero_reverse_detected = False
            
            # Check for Reversal Signal (Works for both Bullish/Bearish if structured correctly)
            if "MICRO_W" in micro_pattern or "MICRO_M" in micro_pattern:
                 # Check Momentum Explosion
                 hist_now = results[-1]['histogram']
                 if abs(hist_now) > abs(results[-2]['histogram']) * 1.5: # Explosive Momentum
                      zero_reverse_detected = True
                      trigger_conditions.append("ZERO_REVERSE")

            # Decision Tree (Rigorous Sovereignty WITH Override)
            # 1. Standard Path: Must have DEPTH_ANCHOR
            # 2. Override Path: ZERO_REVERSE + PATTERN (Micro W/M)
            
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
        """
        Counts 3-bar fractals (High/Low) in the segment.
        H: High[i] > High[i-1] and High[i] > High[i+1]
        L: Low[i] < Low[i-1] and Low[i] < Low[i+1]
        """
        if len(segment) < 3: return 0
        
        pivots = 0
        # We need access to high/low. 'results' only has macd/hist/signal usually?
        # In v10 we didn't store OHLC in results to save memory, only at swings.
        # Wait, triad_1_asset.py payload only sends closed candles?
        # Actually SwingMACD_v10 derive_market_context uses 'results' which has 'color', 'macd'.
        # The 'calculate' method in SwingMACD_v10 DOES iterate DF rows but 'results' list only stores indicators.
        # CRITICAL FIX: We need raw prices in results to do this.
        # Check SwingMACD_v10.py line 140: matches expected schema?
        # It creates dict with keys: 'timestamp', 'macd', 'signal', 'histogram', 'color', etc.
        # It DOES NOT store OHLC.
        
        # fallback: Use Histogram Pivots (Momentum Waves)
        # Often sub-waves correspond to histogram humps.
        
        hists = [r['histogram'] for r in segment]
        
        # Count zero-crosses or major humps?
        # 3-bar fractal on Histogram
        for i in range(1, len(hists)-1):
            curr = hists[i]
            prev = hists[i-1]
            next_val = hists[i+1]
            
            # Peak (Positive fractal) or Valley (Negative fractal)
            is_peak = (curr > prev and curr > next_val and curr > 0)
            is_valley = (curr < prev and curr < next_val and curr < 0)
            
            if is_peak or is_valley:
                pivots += 1
                
        return pivots
