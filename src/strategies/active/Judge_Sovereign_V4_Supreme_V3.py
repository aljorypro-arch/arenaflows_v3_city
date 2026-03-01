# ==============================================================================
# 🛡️🔒 SOVEREIGN SEAL — محمي بموجب المرسوم السيادي
# ==============================================================================
# الملف    : Judge_Sovereign_V4_Supreme_V3.py
# الحالة   : 🧪 LABORATORY — نسخة التجارب المخبرية (دفعات الدخول)
# الإصدار  : V3.0 Lab — بروتوكول التأكيد (40% همس / 90% تأكيد)
# ------------------------------------------------------------------------------
# ⚠️  هذا الملف مخصص لتجارب "الدخول المتدرج":
#     - الدخول الأول < 50% عند الـ Whisper
#     - الدخول الثاني > 80% عند الـ Rocket BOS
# ==============================================================================

import asyncio
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4, MarketContext

class Strategy_Judge_Sovereign_V4_Supreme(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign V4 Supreme V3 (Laboratory Edition)
    
    نسخة مخبرية لتطوير بروتوكول "الدخول المتدرج" (Tiered Entry).
    """
    
    async def setup(self):
        self.vars = {
            "structural_tolerance": 0.0015,
            "trend_armor_mult": 3.0,
            "min_structure_strength": 0.0,
            "retest_threshold": 0.005,
            "volume_multiplier": 1.5
        }
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign_V4(debug=True)
        self.required_timeframes = ['15m']
        self.logger.info(f'[Sovereign_V4_Supreme_V3] 🧪 إطلاق النسخة المخبرية للتجارب.')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Supreme Decision Logic with Position Awareness.
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        # الحصول على حجم المركز الحالي (نسبة مئوية تقريبية)
        current_size = position.get('amount', 0.0) 
        symbol = symbol or "BTCUSDT"
        
        from src.court2.data_warehouse import warehouse
        df = warehouse.get_df(symbol, "15m")
        
        if df is None or len(df) < 100:
            return await self._format_verdict({"action": "HOLD", "reason": f"Warmup... ({len(df) if df is not None else 0}/100)", "is_sideways": True})

        results = self.sovereign.calculate(df, output_format='dataclass')
        context: MarketContext = results.get('market_context')

        current_row = df.iloc[-1]
        is_rocket_escape = False
        is_whisper_detected = False
        
        try:
            recent_states = df['market_state_name'].iloc[-15:].tolist()
            range_duration = recent_states.count("RANGE")
            
            if context.state == "RANGING_BULL" and "RANGE" in recent_states:
                if context.structure_strength > 0 and context.fatigue_index < -1.5:
                    is_whisper_detected = True

            if context.state == "IMPULSE" and "RANGE" in recent_states:
                is_rocket_escape = True
        except Exception as e:
            self.logger.warning(f"⚠️ [ROCKET ALERT] Problem with state tracking: {e}")

        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Structural Analysis Failed", "is_sideways": True})

        current_price = float(df['close'].iloc[-1])
        m_state = context.state
        has_fatigue = context.chord_warning
        
        range_info = self._get_dynamic_range(results.get('swings', []))
        is_in_range_zone = range_info and (current_price <= range_info['high']) and (current_price >= range_info['low'])
        is_breaking_high = range_info and (current_price > range_info['high'])
        has_vol_spike = self._check_volume_climax(df, multiplier=self.vars.get("volume_multiplier", 1.5))
        
        tolerance = self.vars.get("structural_tolerance", 0.0)
        if current_side == "LONG" and context.trend == "BULLISH":
            tolerance *= self.vars.get("trend_armor_mult", 2.0)

        is_consolidation = any(x in m_state for x in ["RANGE", "FLAT", "CHOP", "UNDEFINED"])

        # --- ⚔️ TIERED ENTRY PROTOCOL (V3 Laboratory) ---
        
        # 1. 🤫 WHISPER ENTRY (First Batch < 50%)
        if current_side == "NONE" and is_whisper_detected:
            return await self._format_verdict({
                "action": "BUY",
                "reason": "🤫 WHISPER ENTRY: First batch < 50%. Setting floor.",
                "confidence": 0.40  # الدخول الأول بنسبة 40%
            })

        # 2. 🚀 SUPREME CONFIRMATION (Second Batch > 80%)
        if context.trend == "BULLISH" and not has_fatigue:
            if is_rocket_escape:
                prev_p_high = df['high'].iloc[-2]
                if current_price > prev_p_high:
                    # إذا كان لدينا مركز مفتوح، نصرح بالـ Confirmation
                    is_confirm = "CONFIRMATION" if current_side == "LONG" else "INITIAL ATTACK"
                    conf_level = 0.90 if current_side == "LONG" else 0.70
                    
                    return await self._format_verdict({
                        "action": "BUY",
                        "reason": f"🚀 {is_confirm}: Rocket BOS Confirmed. [Position Aware: {current_side}]",
                        "confidence": conf_level
                    })

        # 3. 🛡️ EXIT PROTOCOL
        if current_side == "LONG":
            last_low_p = 0
            lows = [s.price for s in results.get('swings', []) if s.type == "LOW"]
            if lows: last_low_p = lows[-1]
            
            exit_price_trigger = last_low_p * (1 - tolerance)
            if current_price < exit_price_trigger:
                return await self._format_verdict({
                    "action": "EXIT",
                    "reason": f"📉 STRUCTURAL BREAK: Price ({current_price:.2f}) dipped below Low ({exit_price_trigger:.2f}).",
                    "confidence": 1.0,
                    "is_exit": True
                })

        return await self._format_verdict({"action": "HOLD", "reason": f"Supreme Scanning: {m_state} | Range_Zone: {is_in_range_zone}"})

    def _get_dynamic_range(self, swings: List[Any]) -> Optional[Dict]:
        if len(swings) < 4: return None
        last_swings = swings[-6:]
        highs = [s.price for s in last_swings if s.type == "HIGH"]
        lows = [s.price for s in last_swings if s.type == "LOW"]
        if not highs or not lows: return None
        return {"high": max(highs), "low": min(lows)}

    def _check_volume_climax(self, df: pd.DataFrame, multiplier: float = 2.0) -> bool:
        if 'volume' not in df.columns or len(df) < 20: return False
        avg_vol = df['volume'].rolling(20).mean().iloc[-1]
        return bool(df['volume'].iloc[-1] > (avg_vol * multiplier))

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'is_exit': details.get('is_exit', False),
            'is_sideways': details.get('is_sideways', False)
        }
        self.logger.info(f"verdict judge: {raw}")
        new_raw = await self.can_i_vote(raw, symbol)
        return new_raw
