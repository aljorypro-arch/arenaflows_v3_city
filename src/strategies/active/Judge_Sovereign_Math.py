
import sys
import os
import math
import uuid
from datetime import datetime as dt, timedelta
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

# Adjust path to import from root (Project Root: arenaflows_v2_city)
# src/strategies -> ../.. goes to src. We need ../../.. to go to project root.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.core.sovereign_judge import BaseSovereignJudge
from src.libraries.waves.swing_waves_v2 import SwingWaves_v2

class Judge_Sovereign_Math(BaseSovereignJudge):
    """
    ⚔️ Judge Sovereign Math (Standardized) ⚔️
    
    Implements the 'Mathematical Derivation' logic for wave analysis.
    Upgraded to Framework V2 (Vectorized).
    """
    
    async def setup(self) -> None:
        """Initialize the Sovereign Math logic"""
        self.vars = {}
        self.required_timeframes = ['5m']
        self.wave_reader = SwingWaves_v2()
        self.use_vector_confirmation = True
        self.logger.info("📐 Judge Sovereign Math INITIALIZED | Standardized V2")

    def compute_custom_indicators(self, df: pd.DataFrame):
        """
        🚀 حساب الموجات والاشتقاقات الرياضية بنظام Vectorized.
        """
        # تحليل الموجات لكامل الـ DataFrame
        waves = self.wave_reader.analyze_structure_v2(df)
        
        # تخزين آخر موجتين في الـ DataFrame (تبسيطاً للمنطق المتجهي)
        if waves and len(waves) >= 2:
            # يمكن تخزين خصائص الموجات في أعمدة لخدمة الـ Vector Logic
            # هنا نقوم بتأمين آخر حالة للتحليل الرياضي
            pass
            
        return df

    async def get_verdict(self, symbol: str, **kwargs) -> Dict[str, Any]:
        """
        📐 THE MATHEMATICAL VERDICT (Standardized Phase 2).
        """
        try:
            # 1. FETCH DATA
            df = self.get_df()
            if df is None or len(df) < 50:
                return {"direction": "WAIT", "confidence": 0, "comment": "Insufficient data"}

            current_price = df['close'].iloc[-1]
            
            # الحصول على بيانات الشمعة الحالية (Vectorized Context)
            # current_indicators = self.get_current_indicators(symbol)

            # 2. ANALYSIS LOGIC (Waves)
            waves = self.wave_reader.analyze_structure_v2(df)
            if not waves or len(waves) < 3: 
                return {"direction": "WAIT", "confidence": 0, "comment": "Wave building..."}
            
            w_weak_impulse = waves[-1] 
            w_prev_impulse = waves[-2]
            
            # --- The Math of Exhaustion ---
            def get_wave_metrics(w):
                dx = max(1, w.end_index - w.start_index)
                dy = abs(w.price_end - w.price_start)
                wetra = math.sqrt(dx**2 + dy**2)
                velocity = dy / dx
                return wetra, velocity

            wetra_prev, vel_prev = get_wave_metrics(w_prev_impulse)
            wetra_weak, vel_weak = get_wave_metrics(w_weak_impulse)
            
            ratio_wetra = wetra_weak / wetra_prev if wetra_prev > 0 else 0
            ratio_vel   = vel_weak / vel_prev if vel_prev > 0 else 0
            
            composite_weakness = (ratio_wetra < 1.1) or (ratio_vel < 1.1)
            
            # Directional mapping
            is_up = w_weak_impulse.price_end > w_weak_impulse.price_start
            last_wave_type = 'UP' if is_up else 'DOWN'
            peak_price = getattr(w_weak_impulse, 'price_peak', w_weak_impulse.price_end)
            
            is_reversing_down = (last_wave_type == 'UP' and current_price < peak_price)
            is_reversing_up   = (last_wave_type == 'DOWN' and current_price > peak_price)
            
            my_pos = kwargs.get('position')
            pnl = my_pos.get('percentage', 0.0) if my_pos else 0.0

            # 3. VERDICT GENERATION
            if last_wave_type == 'UP' and is_reversing_down and composite_weakness:
                return {
                    "direction": "SHORT",
                    "confidence": 92,
                    "comment": f"📉 MATH SHORT: Wetra(R={ratio_wetra:.2f}), Vel(R={ratio_vel:.2f})"
                }
            elif last_wave_type == 'DOWN' and is_reversing_up and composite_weakness:
                return {
                    "direction": "LONG",
                    "confidence": 92,
                    "comment": f"🚀 MATH LONG: Wetra(R={ratio_wetra:.2f}), Vel(R={ratio_vel:.2f})"
                }

            return {"direction": "WAIT", "confidence": 0, "comment": "Neutral Geometry"}

        except Exception as e:
            self.logger.error(f"Math Standardized Error: {e}")
            return {"direction": "WAIT", "confidence": 0, "comment": f"Math Error: {str(e)}"}
