# ==============================================================================
# 🛡️🔒 SOVEREIGN SEAL — محمي بموجب المرسوم السيادي
# ==============================================================================
# الملف    : Judge_Sovereign_V4_Supreme_V4.py
# الحالة   : 🧪 LABORATORY — نسخة التجارب المخبرية (خبير التعب والتسليم)
# الإصدار  : V4.0 Lab — بروتوكول "تعب القمة" وتسليم الأمانة للحارس
# ------------------------------------------------------------------------------
# ⚠️  هذا الملف مخصص لتطوير بروتوكول "التسليم والمتابعة":
#     - رصد تعب الـ fatigue_index وتناقص الزخم.
#     - رصد "ذيول البائعين" (Shadows) عند القمم.
#     - إغلاق 50% وتسليم الباقي لـ sovereign_guardian.py.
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
    ⚔️ 👑 Judge Sovereign V4 Supreme V4 (Laboratory Edition)
    
    نسخة مخبرية متخصصة في "حماية القمة" وإدارة التعب.
    """
    
    async def setup(self):
        self.vars = {
            "structural_tolerance": 0.0015,
            "trend_armor_mult": 3.0,
            "min_structure_strength": 0.0,
            "retest_threshold": 0.005,
            "volume_multiplier": 1.5,
            "fatigue_exit_threshold": -0.8, # العتبة التي يبدأ عندها القلق
            "tail_sensitivity": 0.6          # حساسية فتائل الشموع (60% من جسم الشمعة)
        }
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign_V4(debug=True)
        self.required_timeframes = ['15m']
        self.logger.info(f'[Sovereign_V4_Supreme_V4] 🏛️ تدشين خبير التعب وحماية القمم.')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Supreme Decision Logic with Fatigue Awareness and Handover Protocol.
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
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
            if context.state == "RANGING_BULL" and "RANGE" in recent_states:
                if context.structure_strength > 0 and context.fatigue_index < -1.5:
                    is_whisper_detected = True

            if context.state == "IMPULSE" and "RANGE" in recent_states:
                is_rocket_escape = True
        except Exception as e:
            self.logger.warning(f"⚠️ [FATIGUE ALERT] Problem with state tracking: {e}")

        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Structural Analysis Failed", "is_sideways": True})

        current_price = float(df['close'].iloc[-1])
        m_state = context.state
        has_fatigue_warning = context.chord_warning
        
        # --- 🛡️ FATIGUE & PEAK DETECTION (The specialist logic) ---
        is_peak_fatigue = False
        if current_side == "LONG":
            # 1. مراقبة تدهور مؤشر التعب (Moving towards zero or positive)
            # إذا كان التعب يزحف فوق العتبة المحددة (مثلاً من -2.0 إلى -0.7)
            if context.fatigue_index > self.vars.get("fatigue_exit_threshold", -0.8):
                # 2. رصد "ذيول البائعين" (Sellers' Tails)
                # الفتيل العلوي طويل مقارنة بجسم الشمعة
                upper_shadow = current_row['high'] - max(current_row['open'], current_row['close'])
                body_size = abs(current_row['open'] - current_row['close'])
                
                if upper_shadow > (body_size * self.vars.get("tail_sensitivity", 0.6)):
                    is_peak_fatigue = True
                    self.logger.warning(f"🚨 [PEAK ALERT] Fatigue detected: Index={context.fatigue_index:.2f} | Tail detected!")

        # --- ⚔️ EXECUTION PROTOCOL ---

        # A. 🤝 THE HANDOVER PROTOCOL (تسليم الأمانة)
        if current_side == "LONG" and is_peak_fatigue:
            # 1. إرسال إشارة التسليم عبر ناقل الرسائل للحارس
            try:
                handover_payload = {
                    "symbol": symbol,
                    "side": "LONG",
                    "reason": "PEAK_FATIGUE_DETECTED",
                    "fatigue_index": context.fatigue_index,
                    "judge": "Supreme_V4"
                }
                # نشر الرسالة فوراً عبر الدالة الصحيحة emit
                await self.emit("position.handover", handover_payload, priority=0)
                self.logger.info(f"🤝 [HANDOVER] Sent handover signal to SovereignGuardian for {symbol}")
            except Exception as e:
                self.logger.error(f"❌ [HANDOVER ERROR] Failed to signal Guardian: {e}")

            # 2. قرار القاضي: إغلاق مدروس لـ 50%
            return await self._format_verdict({
                "action": "SELL", # أو EXIT بنسبة 50% بناءً على دعم البوابة
                "confidence": 0.50, # ستقوم البوابة بإغلاق نصف الحل
                "reason": f"🛑 FATIGUE EXIT (50%): Momentum decay ({context.fatigue_index:.2f}) + Sellers' Tails. Handing over the rest.",
                "is_exit": True
            })

        # B. 🤫 WHISPER ENTRY
        if current_side == "NONE" and is_whisper_detected:
            return await self._format_verdict({
                "action": "BUY",
                "reason": "🤫 WHISPER ENTRY: First batch < 50%. Setting floor.",
                "confidence": 0.40 
            })

        # C. 🚀 SUPREME CONFIRMATION
        if context.trend == "BULLISH" and not has_fatigue_warning:
            if is_rocket_escape:
                prev_p_high = df['high'].iloc[-2]
                if current_price > prev_p_high:
                    is_confirm = "CONFIRMATION" if current_side == "LONG" else "INITIAL ATTACK"
                    conf_level = 0.90 if current_side == "LONG" else 0.70
                    
                    return await self._format_verdict({
                        "action": "BUY",
                        "reason": f"🚀 {is_confirm}: Rocket BOS Confirmed. [Position Aware: {current_side}]",
                        "confidence": conf_level
                    })

        # D. 🛡️ STRUCTURAL BREAK EXIT
        if current_side == "LONG":
            lows = [s.price for s in results.get('swings', []) if s.type == "LOW"]
            if lows:
                exit_price_trigger = lows[-1] * (1 - self.vars.get("structural_tolerance", 0.0015) * self.vars.get("trend_armor_mult", 3.0))
                if current_price < exit_price_trigger:
                    return await self._format_verdict({
                        "action": "EXIT",
                        "reason": f"📉 STRUCTURAL BREAK: Price ({current_price:.2f}) dipped below Low ({exit_price_trigger:.2f}).",
                        "confidence": 1.0,
                        "is_exit": True
                    })

        return await self._format_verdict({"action": "HOLD", "reason": f"Supreme Scanning: {m_state} | Fatigue: {context.fatigue_index:.2f}"})

    def _get_dynamic_range(self, swings: List[Any]) -> Optional[Dict]:
        if len(swings) < 4: return None
        last_swings = swings[-6:]
        highs = [s.price for s in last_swings if s.type == "HIGH"]
        lows = [s.price for s in last_swings if s.type == "LOW"]
        if not highs or not lows: return None
        return {"high": max(highs), "low": min(lows)}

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
