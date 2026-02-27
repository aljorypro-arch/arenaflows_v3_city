# ==============================================================================
# 🛡️🔒 SOVEREIGN SEAL — محمي بموجب المرسوم السيادي
# ==============================================================================
# الملف    : Judge_Sovereign_V4_Supreme_V3_Pure.py
# الحالة   : ✅ SEALED — النسخة النقية المستعادة
# الإصدار  : V4.5 Supreme Pure — نسخة "الجوهر الهجومي"
# ==============================================================================

import asyncio
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4, MarketContext

class Strategy_Judge_Sovereign_V4_Pure(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign V4 Pure (The Lost Algorithm)
    
    This version is 100% identical to V2 but with the "Structure Strength" seal removed.
    It returns the judge to its original aggressive and profitable behavior.
    """
    
    async def setup(self):
        self.vars = {
            "structural_tolerance": 0.0015,  # المستعاد من testA.py: 15 basis points
            "trend_armor_mult": 3.0,         # المستعاد من testA.py: Triple tolerance
            "retest_threshold": 0.005,       # المستعاد من testA.py: 0.5% buffer
            "volume_multiplier": 1.5         # المستعاد من testA.py: Volume confirmation
        }
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign_V4(debug=True)
        self.required_timeframes = ['15m']
        
        # 🧠 SOVEREIGN MEMORY: الذاكرة السيادية
        self.judicial_bias = "NEUTRAL"      # NEUTRAL, BULLISH, BEARISH
        self.last_reversal_event = None     # لتخزين سبب التحول الهيكلي
        self.logger.info(f'[Sovereign_V4_Supreme_Pure] 🚀 إطلاق النسخة V4 مع الذاكرة الهيكلية (Structural Reversal).')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        symbol = symbol or "BTCUSDT"
        
        from src.court2.data_warehouse import warehouse
        df = warehouse.get_df(symbol, "15m")
        
        if df is None or len(df) < 100:
            return await self._format_verdict({"action": "HOLD", "reason": f"Warmup...", "is_sideways": True})

        results = self.sovereign.calculate(df, output_format='dataclass')
        swings = results.get('swings', [])
        context: MarketContext = results.get('market_context')
        
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Structural Analysis Failed", "is_sideways": True})

        current_price = float(df['close'].iloc[-1])
        m_state = context.state
        has_fatigue = context.chord_warning
        
        range_info = self._get_dynamic_range(swings)
        is_in_range_zone = False
        if range_info:
            is_in_range_zone = (current_price <= range_info['high']) and (current_price >= range_info['low'])

        is_breaking_high = range_info and (current_price > range_info['high'])
        is_breaking_low = range_info and (current_price < range_info['low'])

        has_vol_spike = self._check_volume_climax(df, multiplier=self.vars.get("volume_multiplier", 1.5))
        high_velocity = context.structure_strength > 0.6

        tolerance = self.vars.get("structural_tolerance", 0.0)
        if (current_side == "LONG" and context.trend == "BULLISH") or (current_side == "SHORT" and context.trend == "BEARISH"):
            tolerance *= self.vars.get("trend_armor_mult", 2.0)

        is_consolidation = any(x in m_state for x in ["RANGE", "FLAT", "CHOP", "UNDEFINED"])

        # --- 🛡️ SOVEREIGN BIAS UPDATE (Logical Sync) ---
        if context.trend == "BULLISH" and self.judicial_bias == "BEARISH":
            self.judicial_bias = "NEUTRAL" # Reset if trend confirms change

        # --- ⚔️ PURE ENTRY LOGIC (WITH JUDICIAL MEMORY) ---
        if current_side == "NONE":
            retest_threshold = self.vars.get("retest_threshold", 0.005)
            
            # BULLISH CASE (LONG %100 Logic)
            if context.trend == "BULLISH" and not has_fatigue:
                # إذا كان لدينا ذاكرة تحول صاعد (REVERSAL)، ندخل بقوة أكبر
                if self.judicial_bias == "BULLISH":
                    return await self._format_verdict({
                        "action": "BUY",
                        "reason": f"🚀 LONG %100: Structural Reversal Confirmed. Memory: {self.last_reversal_event}",
                        "confidence": 1.0
                    }, symbol)

                if is_consolidation or is_in_range_zone:
                    if is_breaking_high:
                        distance_pct = (current_price - range_info['high']) / range_info['high']
                        if distance_pct <= retest_threshold:
                            if has_vol_spike or high_velocity:
                                return await self._format_verdict({
                                    "action": "BUY",
                                    "reason": f"🚀 PURE SUPREME BREAKOUT: Price smashed High ({range_info['high']:.2f}).",
                                    "confidence": 0.95
                                }, symbol)
                elif m_state == "ZIGZAG_BULL" and not is_in_range_zone:
                    current_time = df.index[-1]
                    active_events = warehouse.get_events(symbol, timestamp=current_time)
                    has_structural_confirm = any(e.get('type') in ["BOS", "ZoneType.ORDER_BLOCK", "ZoneType.FVG"] for e in active_events)
                    
                    if has_structural_confirm:
                        return await self._format_verdict({
                            "action": "BUY",
                            "reason": f"Pure Continuation: {m_state} confirmed with structural anchor.",
                            "confidence": context.confidence
                        }, symbol)
            
            # BEARISH CASE (Rejected if biased BULLISH)
            if context.trend == "BEARISH" and not has_fatigue and self.judicial_bias != "BULLISH":
                if is_consolidation or is_in_range_zone:
                    if is_breaking_low:
                        distance_pct = (range_info['low'] - current_price) / range_info['low']
                        if distance_pct <= retest_threshold:
                            if has_vol_spike or high_velocity:
                                return await self._format_verdict({
                                    "action": "SELL",
                                    "reason": f"🚀 PURE SUPREME BREAKOUT: Price dumped below Low ({range_info['low']:.2f}).",
                                    "confidence": 0.95
                                }, symbol)
                elif m_state == "ZIGZAG_BEAR" and not is_in_range_zone:
                    current_time = df.index[-1]
                    active_events = warehouse.get_events(symbol, timestamp=current_time)
                    has_structural_confirm = any(e.get('type') in ["BOS", "ZoneType.ORDER_BLOCK", "ZoneType.FVG"] for e in active_events)
                    
                    if has_structural_confirm:
                        return await self._format_verdict({
                            "action": "SELL",
                            "reason": f"Pure Bearish Continuation: {m_state} confirmed with structural anchor.",
                            "confidence": context.confidence
                        }, symbol)
            elif self.judicial_bias == "BULLISH" and context.trend == "BEARISH":
                 self.logger.info(f"🚫 [REJECTED SELL] Stupid Trade Blocked: Judicial Memory is BULLISH.")

        # --- ⚔️ EXIT LOGIC (WITH MEMORY INJECTION) ---
        elif current_side != "NONE":
            last_high_p = 0
            last_low_p = float('inf')
            highs = [s.price for s in swings if s.type == "HIGH"]
            lows = [s.price for s in swings if s.type == "LOW"]
            if highs: last_high_p = highs[-1]
            if lows: last_low_p = lows[-1]

            if current_side == "LONG":
                exit_price_trigger = last_low_p * (1 - tolerance)
                if current_price < exit_price_trigger:
                    self.judicial_bias = "BEARISH" # تحول الهيكل لهابط
                    self.last_reversal_event = "BOS DOWN / Price below Low"
                    return await self._format_verdict({
                        "action": "EXIT",
                        "reason": f"📉 Pure Structural Exit: Price below Low. Judicial Bias: BEARISH",
                        "confidence": 1.0,
                        "is_exit": True
                    }, symbol)

            if current_side == "SHORT":
                prev_close_1 = df['close'].iloc[-2]
                prev_close_2 = df['close'].iloc[-3]
    
                exit_price_trigger = last_high_p * (1 + tolerance)
                if current_price > exit_price_trigger and prev_close_1 > last_high_p and prev_close_2 > last_high_p:
                    # 🔥 THE REVERSAL MOMENT: عندما يخرج من بيع بسبب كسر قمة
                    self.judicial_bias = "BULLISH" # تحول الهيكل لصاعد
                    self.last_reversal_event = "BOS UP / Double Close above High"
                    return await self._format_verdict({
                        "action": "EXIT",
                        "reason": f"🚀 Pure Structural Exit: Price above High.sssexy | Judicial Bias: BULLISH",
                        "confidence": 1.0,
                        "is_exit": True
                    }, symbol)

        return await self._format_verdict({"action": "HOLD", "reason": f"Pure Scanning... (Bias: {self.judicial_bias})"}, symbol)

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
        return await self.can_i_vote(raw, symbol)
