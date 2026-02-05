
import sys
import os
import math
import uuid
from datetime import datetime as dt, timedelta
import pandas as pd
import numpy as np

# Adjust path to import from root (Project Root: arenaflows_v2_city)
# src/strategies -> ../.. goes to src. We need ../../.. to go to project root.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.strategies.active.Judge_Sovereign_V3 import Judge_Sovereign_V3
from src.libraries.waves.swing_waves_v2 import SwingWaves_v2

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
        # Get current price first for entry_price
        df = self.get_df()
        current_price = df['close'].iloc[-1] if df is not None and not df.empty else 0.0
        
        # Generate unique verdict ID (inspired by trace_id from the first city)
        verdict_id = str(uuid.uuid4())
        
        verdict = {
            'verdict_id': verdict_id,  # Unique identifier for this verdict
            'timestamp': dt.now().isoformat(),  # ISO format timestamp
            'signature': self.name,  # Judge's signature
            'entry_price': current_price,  # Proposed entry price
            'direction': 'WAIT',
            'confidence': 0,
            'comment': 'Monitoring...',
            'stop_loss': None,
            'take_profit': None
        }

        try:
            # 1. FETCH DATA & WAVES
            if df is None:
                df = self.get_df()
                
            if df is None or df.empty or len(df) < 50: 
                return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0.0, 'comment': 'Not enough data'}, symbol)

            # 🕒 CHRONOS GATE V3 (TIME SOVEREIGNTY)
            # We check time strictly using simulation time.
            last_ts = df.index[-1] if hasattr(df, 'index') and isinstance(df.index, pd.DatetimeIndex) else df['timestamp'].iloc[-1]
            sim_time = pd.to_datetime(last_ts)
            chronos_status = self.chronos.check_access(sim_time)
            is_closed = chronos_status['status'] == "CLOSED"
            
            self.logger.info(f"DEBUG: Sim Time: {sim_time} | Status: {chronos_status['status']}")
            
            if is_closed:
                verdict['comment'] = f"🕒 CHRONOS LOCKED: {chronos_status['reason']}"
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
            in_position = False
            if my_pos and my_pos.get('side'):
                side = my_pos['side'].upper()
                pnl = my_pos.get('percentage', 0.0)
                in_position = True
                self.logger.info(f"🔎 AWARE: Monitoring Open {side} Position | Current PNL: {pnl:.2f}%")
                
                # Check for EXIT conditions based on Math exhaustion
                is_long_pos = side in ['LONG', 'BUY']
                is_short_pos = side in ['SHORT', 'SELL']
                
                if (is_long_pos or is_short_pos) and pnl > 2.0 and ratio_vel < 0.20:
                    verdict['direction'] = 'EXIT'
                    verdict['comment'] = f"💰 MATH EXIT ({side}): Profit {pnl:.2f}% | Velocity Crash (R={ratio_vel:.2f}) - Taking profit now"
                    verdict['confidence'] = 100.0
                    return verdict

            # 4. MAP V2 TYPES TO DIRECTIONAL (UP/DOWN)
            current_price = df['close'].iloc[-1]
            last_wave_type = w_weak_impulse.type
            # Map 'IMPULSE' to 'UP' and 'CORRECTION' to 'DOWN' based on price direction
            # If price_end > price_start it's UP
            is_up = w_weak_impulse.price_end > w_weak_impulse.price_start
            last_wave_type = 'UP' if is_up else 'DOWN'

            # ✅ IMPROVEMENT: Safety check for price_peak
            # Some waves might not have price_peak attribute
            has_peak = hasattr(w_weak_impulse, 'price_peak') and w_weak_impulse.price_peak is not None
            
            if not has_peak:
                # Fallback: use price_end as reference point
                peak_price = w_weak_impulse.price_end
            else:
                peak_price = w_weak_impulse.price_peak

            # Reversal logic detection (ORIGINAL LOGIC - NO CHANGE)
            is_reversing_down = (last_wave_type == 'UP' and current_price < peak_price)
            is_reversing_up   = (last_wave_type == 'DOWN' and current_price > peak_price)
            
            # 5. ENTRY LOGIC (TANAQOD + VELOCITY)
            if is_closed:
                # If session is closed, we don't even check for entries
                verdict['comment'] += f" | 🕒 CHRONOS LOCKED: {chronos_status['reason']}"
                return verdict
            # 2. ANALYSIS LOGIC
            # Composite weakness is our key gate
            # Increased sensitivity: 1.1 instead of 0.9
            composite_weakness = (ratio_wetra < 1.1) or (ratio_vel < 1.1) 
            # We allow bypassing trend filter because this is a reversal strategy
            verdict['bypass_trend_filter'] = True
            
            # ✅ COMPLETE POSITION AWARENESS: Handle all in-position scenarios
            if in_position:
                is_long_pos = side in ['LONG', 'BUY']
                is_short_pos = side in ['SHORT', 'SELL']
                
                # Check if entry conditions still apply
                conditions_still_valid = False
                if is_long_pos and last_wave_type == 'DOWN' and is_reversing_up and composite_weakness:
                    conditions_still_valid = True
                elif is_short_pos and last_wave_type == 'UP' and is_reversing_down and composite_weakness:
                    conditions_still_valid = True
                
                # Scenario 1: Profitable trade (> 3%) with valid conditions → SMART HOLD
                if pnl > 3.0 and conditions_still_valid:
                    verdict['direction'] = 'WAIT'
                    verdict['comment'] = f"💎 SMART HOLD: In profitable {side} +{pnl:.2f}% | Current setup confirms my entry was correct - staying positioned"
                    verdict['confidence'] = 100.0
                    self.logger.info(f"💎 HOLD CONFIRMED: {side} +{pnl:.2f}% with valid conditions (Wetra:{ratio_wetra:.2f}, Vel:{ratio_vel:.2f}) - opportunity reinforces my position")
                    return verdict
                
                # Scenario 2: Good profit (> 2%) but velocity crashed → EXIT
                elif pnl > 2.0 and ratio_vel < 0.20:
                    verdict['direction'] = 'EXIT'
                    verdict['comment'] = f"💰 MATH EXIT ({side}): Profit {pnl:.2f}% | Velocity Crash (R={ratio_vel:.2f}) - Taking profit now"
                    verdict['confidence'] = 100.0
                    self.logger.info(f"💰 EXIT TRIGGERED: {side} +{pnl:.2f}% with velocity crash - securing profit")
                    return verdict
                
                # Scenario 3: In position but conditions don't warrant HOLD/EXIT → WAIT (monitor)
                else:
                    verdict['direction'] = 'WAIT'
                    verdict['comment'] = f"👁️ Monitoring {side} position | PNL: {pnl:+.2f}% | Wetra:{ratio_wetra:.2f}, Vel:{ratio_vel:.2f}"
                    verdict['confidence'] = 50.0
                    self.logger.info(f"👁️ MONITORING: {side} position at {pnl:+.2f}% - waiting for HOLD/EXIT conditions")
                    return verdict
            
            # Bearish Contradiction (Short) - ORIGINAL LOGIC
            if last_wave_type == 'UP' and is_reversing_down and composite_weakness:
                 verdict['direction'] = 'SHORT'
                 verdict['comment'] = f"📉 MATH SHORT: Wetra(R={ratio_wetra:.2f}), Vel(R={ratio_vel:.2f})"
                 verdict['stop_loss'] = peak_price  # Using safe peak_price
                 verdict['confidence'] = 98.0

            # Bullish Contradiction (Long) - ORIGINAL LOGIC
            elif last_wave_type == 'DOWN' and is_reversing_up and composite_weakness:
                 verdict['direction'] = 'LONG'
                 verdict['comment'] = f"🚀 MATH LONG: Wetra(R={ratio_wetra:.2f}), Vel(R={ratio_vel:.2f}) | Bypass: OK"
                 verdict['stop_loss'] = peak_price  # Using safe peak_price
                 verdict['confidence'] = 98.0
            
            # If no entry signal and in position with profit < 3%, default is WAIT
            # Note: If too many WAIT verdicts, Truth Layer will provide detailed analysis
            
            # Data for UI/Logs
            verdict['math_data'] = {
                'ratio_wetra': ratio_wetra, 'ratio_vel': ratio_vel,
                'pnl_at_session': pnl
            }

        except Exception as e:
            self.logger.error(f"Math Error: {e}")
            verdict['comment'] += f" | Math Error: {e}"
            
        return verdict
