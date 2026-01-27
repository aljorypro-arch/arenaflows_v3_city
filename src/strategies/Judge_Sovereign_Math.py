
import sys
import os
import math
from datetime import datetime
import pandas as pd
import numpy as np

# Adjust path to import from root (Project Root: arenaflows_v2_city)
# src/strategies -> ../.. goes to src. We need ../../.. to go to project root.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.strategies.Judge_Sovereign_V3 import Judge_Sovereign_V3
from src.lab.SwingWaves_v2 import SwingWaves_v2

class Judge_Sovereign_Math(Judge_Sovereign_V3):
    """
    ⚔️ Judge Sovereign Math (Al-Wetra Edition) ⚔️
    
    Implements the 'Mathematical Derivation' logic for wave analysis.
    Focuses on:
    1. Vector Analysis (Hypotenuse/Chord calculation).
    2. Pivot Point Geometry.
    3. Mathematical Agreement (Confirmation).
    """
    
    def __init__(self, name="Judge_Sovereign_Math", bus=None, **kwargs):
        super().__init__(name, bus, **kwargs)
        self.wave_reader = SwingWaves_v2()
        # Settings for Math Logic
        self.use_vector_confirmation = True

    def calculate_vectors(self, df, start_idx, direction='UP', max_skip=3):
        """
        Scans for potential 'Monowaves' from a start point by skipping subsequent pivots.
        Returns a list of candidate waves with their Vector (Hypotenuse) and Slope.
        """
        candidates = []
        # Simple local extrema detection for demonstration
        # In production, this would use the robust SwingWaves structure
        
        subset = df.iloc[start_idx+1:]
        
        # Determine target function (max for UP, min for DOWN)
        target_func = np.greater if direction == 'UP' else np.less
        
        pivots = []
        # Find next N local extrema
        # structured search: finding peaks/valleys
        # accurate logic: relying on SwingWaves would be better, but implementing raw scan for "Next Max" visualization
        
        # Let's use a simplified approach: Scan for the next N highs
        curr_pivots_found = 0
        search_range = 50 # reasonable lookahead
        
        for i in range(1, min(len(subset), search_range)):
            idx = start_idx + i
            is_pivot = False
            
            # Basic pivot check (High > neighbors)
            if idx > 0 and idx < len(df) - 1:
                if direction == 'UP':
                    if df['high'].iloc[idx] > df['high'].iloc[idx-1] and df['high'].iloc[idx] > df['high'].iloc[idx+1]:
                        is_pivot = True
                else:
                    if df['low'].iloc[idx] < df['low'].iloc[idx-1] and df['low'].iloc[idx] < df['low'].iloc[idx+1]:
                        is_pivot = True
            
            if is_pivot:
                pivots.append(idx)
                curr_pivots_found += 1
                if curr_pivots_found > max_skip:
                    break
        
        # Calculate Vectors for each found pivot (Skip 0, 1, 2...)
        start_price = df['low'].iloc[start_idx] if direction == 'UP' else df['high'].iloc[start_idx]
        
        for i, pivot_idx in enumerate(pivots):
            end_price = df['high'].iloc[pivot_idx] if direction == 'UP' else df['low'].iloc[pivot_idx]
            
            dx = pivot_idx - start_idx
            dy = abs(end_price - start_price)
            
            hypotenuse = math.sqrt(dx**2 + dy**2)
            slope = dy / dx if dx != 0 else 0
            
            candidates.append({
                'skip': i,
                'end_idx': pivot_idx,
                'price_delta': dy,
                'time_delta': dx,
                'vector_wetra': hypotenuse,
                'velocity': slope
            })
            
        return candidates

    async def get_verdict(self, symbol: str, my_pos: dict = None) -> dict:
        """
        📐 THE MATHEMATICAL VERDICT (The Logic of Contradiction).
        Accepts my_pos for Position Awareness and Exit Strategy.
        Uses local dataframe and wave analyzer.
        """
        verdict = {
            'direction': 'WAIT',
            'confidence': 0,
            'comment': 'Monitoring...',
            'stop_loss': None,
            'take_profit': None
        }

        try:
            # 🕒 CHRONOS GATE V3 (TIME SOVEREIGNTY)
            # We check time strictly. 
            # If CLOSED: Only EXIT logic is allowed. New entries (LONG/SHORT) are blocked.
            chronos_status = self.chronos.check_access()
            is_closed = chronos_status['status'] == "CLOSED"
            
            # 1. FETCH DATA & WAVES
            df = self.get_df()
            if df is None or df.empty or len(df) < 50: 
                return verdict

            waves = self.wave_reader.analyze_structure_v2(df)
            if not waves or len(waves) < 3: 
                return verdict
            
            # --- THE WAVE MONOLITH ---
            w_weak_impulse = waves[-1] # The latest wave (should be weakening)
            w_prev_impulse = waves[-2] # The previous dominant wave (or correction)
            
            # 2. CALCULATE RATIOS (The Math of Exhaustion)
            def get_wave_metrics(w):
                # Use object attributes: w.end_index, w.start_index, w.price_end, w.price_start
                dx = max(1, w.end_index - w.start_index) # Time (At least 1 bar)
                dy = abs(w.price_end - w.price_start)    # Price
                wetra = math.sqrt(dx**2 + dy**2)          # Hypotenuse (Total Effort/Distance)
                velocity = dy / dx                        # Speed (Price per Bar)
                return wetra, velocity

            wetra_prev, vel_prev = get_wave_metrics(w_prev_impulse)
            wetra_weak, vel_weak = get_wave_metrics(w_weak_impulse)
            
            ratio_wetra = wetra_weak / wetra_prev if wetra_prev > 0 else 0
            ratio_vel   = vel_weak / vel_prev if vel_prev > 0 else 0
            
            # 🔍 DEBUG: Log the Math
            self.logger.info(f"📐 MATH CHECK | Prev({w_prev_impulse.type}) -> Weak({w_weak_impulse.type})")
            self.logger.info(f"   🌊 Wetra: {wetra_prev:.2f} -> {wetra_weak:.2f} (Ratio: {ratio_wetra:.2f})")
            self.logger.info(f"   🚀 Vel:   {vel_prev:.2f} -> {vel_weak:.2f} (Ratio: {ratio_vel:.2f})")

            # 3. POSITION AWARENESS (EXIT LOGIC)
            pnl = 0.0
            if my_pos and my_pos.get('side'):
                side = my_pos['side'].upper()
                pnl = my_pos.get('percentage', 0.0)
                self.logger.info(f"🔎 AWARE: Monitoring Open {side} Position | Current PNL: {pnl:.2f}%")
                
                # Check for EXIT conditions based on Math exhaustion
                is_long_pos = side in ['LONG', 'BUY']
                is_short_pos = side in ['SHORT', 'SELL']
                
                if (is_long_pos or is_short_pos) and pnl > 0.2 and ratio_vel < 0.20:
                    verdict['direction'] = 'EXIT'
                    verdict['comment'] = f"💰 MATH EXIT ({side}): Profit {pnl:.2f}% | Velocity Crash(R={ratio_vel:.2f})"
                    verdict['confidence'] = 100.0
                    return verdict

            # 4. MAP V2 TYPES TO DIRECTIONAL (UP/DOWN)
            current_price = df['close'].iloc[-1]
            last_wave_type = w_weak_impulse.type
            # Map 'IMPULSE' to 'UP' and 'CORRECTION' to 'DOWN' based on price direction
            # If price_end > price_start it's UP
            is_up = w_weak_impulse.price_end > w_weak_impulse.price_start
            last_wave_type = 'UP' if is_up else 'DOWN'

            # Reversal logic detection
            is_reversing_down = (last_wave_type == 'UP' and current_price < w_weak_impulse.price_peak)
            is_reversing_up   = (last_wave_type == 'DOWN' and current_price > w_weak_impulse.price_peak)
            
            # 5. ENTRY LOGIC (TANAQOD + VELOCITY)
            if is_closed:
                # If session is closed, we don't even check for entries
                verdict['comment'] += f" | 🕒 CHRONOS LOCKED: {chronos_status['reason']}"
                return verdict

            composite_weakness = (ratio_wetra < 0.90) or (ratio_vel < 0.90)
            
            # Bearish Contradiction (Short)
            if last_wave_type == 'UP' and is_reversing_down and composite_weakness:
                 verdict['direction'] = 'SHORT'
                 verdict['comment'] = f"📉 MATH SHORT: Wetra(R={ratio_wetra:.2f}), Vel(R={ratio_vel:.2f})"
                 verdict['stop_loss'] = w_weak_impulse.price_peak 
                 verdict['confidence'] = 98.0

            # Bullish Contradiction (Long)
            elif last_wave_type == 'DOWN' and is_reversing_up and composite_weakness:
                 verdict['direction'] = 'LONG'
                 verdict['comment'] = f"🚀 MATH LONG: Wetra(R={ratio_wetra:.2f}), Vel(R={ratio_vel:.2f})"
                 verdict['stop_loss'] = w_weak_impulse.price_peak
                 verdict['confidence'] = 98.0
            
            # Data for UI/Logs
            verdict['math_data'] = {
                'ratio_wetra': ratio_wetra, 'ratio_vel': ratio_vel,
                'pnl_at_session': pnl
            }

        except Exception as e:
            self.logger.error(f"Math Error: {e}")
            verdict['comment'] += f" | Math Error: {e}"
            
        return verdict
