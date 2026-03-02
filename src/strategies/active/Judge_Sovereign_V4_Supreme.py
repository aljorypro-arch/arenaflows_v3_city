# ==============================================================================
# 🛡️🔒 SOVEREIGN SEAL — محمي بموجب المرسوم السيادي
# ==============================================================================
# الملف    : Judge_Sovereign_V4_Supreme.py
# الحالة   : ✅ SEALED — ممنوع التعديل
# الإصدار  : V4.5 Supreme — النسخة النهائية المعتمدة
# آخر نتيجة: +20.43% | 12 صفقة | MDD: 4.82% | Win Rate: 66.7%
# تاريخ الختم: 2026-02-25
# المرجع   : RULE-060 (Absolute Locks) | docs/PROTECTION_PROTOCOL.md
# ------------------------------------------------------------------------------
# ⚠️  أي تعديل على هذا الملف يتطلب:
#     1. شرح المشكلة الكاملة
#     2. تقرير Before/After Impact
#     3. موافقة سيادية صريحة
#     4. نسخة احتياطية .bac قبل التعديل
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
    ⚔️ 👑 Judge Sovereign V4 Supreme (New Elite Generation)
    
    This judge is built specifically to harness the power of the Sovereign V4 Engine.
    It focus on mathematical structure integrity and 'Wave-Aware' risk management.
    """
    
    async def setup(self):
        self.vars = {}
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign_V4(debug=False)
        self.required_timeframes = ['15m']
        self.logger.info(f'[Sovereign_V4_Supreme] 🚀 إطلاق القاضي السيادي الأعلى (V4 Supreme).')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Supreme Decision Logic.
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        symbol = symbol or "BTCUSDT"
        
        from src.court2.data_warehouse import warehouse
        df = warehouse.get_df(symbol, "15m")
        
        if df is None or len(df) < 100:
            return await self._format_verdict({"action": "HOLD", "reason": f"Warmup... ({len(df) if df is not None else 0}/100)", "is_sideways": True})

        # 🧠 V4.5 Ultimate Calculation
        results = self.sovereign.calculate(df, output_format='dataclass')
        swings = results.get('swings', [])

        context: MarketContext = results.get('market_context')



        





        
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Structural Analysis Failed", "is_sideways": True})

        current_price = float(df['close'].iloc[-1])
        m_state = context.state
        has_fatigue = context.chord_warning

        # 🔍 Structural Investigation (The Evidence)
        current_time = df.index[-1]
        active_events = warehouse.types(symbol, timestamp=current_time)
        self.logger.info(f"🏛️ [INVESTIGATION] Active Events: {active_events}")
        
        # 📏 High-Resolution Range Discovery (The Box)
        range_info = self._get_dynamic_range(swings)
        is_in_range_zone = False
        if range_info:
            is_in_range_zone = (current_price <= range_info['high']) and (current_price >= range_info['low'])

        # 🚀 BREAKOUT LOGIC: Are we actually breaking the box?
        is_breaking_high = range_info and (current_price > range_info['high'])
        is_breaking_low = range_info and (current_price < range_info['low'])

        # 🔊 Volume & Physics Filters
        has_vol_spike = self._check_volume_climax(df)
        high_velocity = context.structure_strength > 0.6 # High momentum discovery

        # --- ⚔️ SUPREME V4.5 LOGIC ---

        # 1. 🛡️ Absolute Protection: No Entries inside Range/Side/Chop
        is_consolidation = any(x in m_state for x in ["RANGE", "FLAT", "CHOP", "UNDEFINED"])

        self.logger.info(f"Trend: {context.trend}")
        self.logger.info(f"State: {context.state}")
        self.logger.info(f"Fatigue: {context.chord_warning}")
        self.logger.info(f"Structure Strength: {context.structure_strength}")
        self.logger.info(f"In Range: {is_in_range_zone}")
        self.logger.info(f"Breaking High: {is_breaking_high}")
        self.logger.info(f"Breaking Low: {is_breaking_low}")
        self.logger.info(f"Volume Spike: {has_vol_spike}")
        
        # 2. 🚀 ENTRY PROTOCOL (Sovereign Decree: BREAKOUT ONLY)
        if current_side == "NONE":
            # --- 🛡️ VWAP & EMA PROTECTIONS ---
            # Calculate EMA 200
            ema_200 = df['close'].ewm(span=200, adjust=False).mean().iloc[-1]
            
            # Calculate VWAP
            typical_price = (df['high'] + df['low'] + df['close']) / 3
            vwap = (typical_price * df['volume']).cumsum() / df['volume'].cumsum()
            current_vwap = vwap.iloc[-1]
            
            # Check VWAP slope over last 5 candles (Trend Recovery Detection)
            if len(vwap) >= 5:
                vwap_slope = current_vwap - vwap.iloc[-5] 
            else:
                vwap_slope = 0
                
            is_vwap_support = (current_price > current_vwap) and (vwap_slope > 0)
            
            # ⛔ The Gatekeeper: Strict Downtrend / Suppressed Sideways
            if current_price < ema_200 and current_price < current_vwap:
                self.logger.info(f"🛡️ GATEKEEPER BLOCK: Price < EMA 200 ({ema_200:.2f}) & VWAP ({current_vwap:.2f})")
                return await self._format_verdict({
                    "action": "HOLD", 
                    "reason": f"🛡️ SOVEREIGN BLOCK: Price ({current_price:.2f}) is strictly BELOW EMA200 ({ema_200:.2f}) & VWAP ({current_vwap:.2f}). No LONG allowed."
                })

            # BULLISH CASE
            if context.trend == "BULLISH" and not has_fatigue:
                # Rule A: If we were in consolidation, we MUST break out
                if is_consolidation or is_in_range_zone:
                    if is_breaking_high and (has_vol_spike or high_velocity):
                         return await self._format_verdict({
                            "action": "BUY",
                            "reason": f"🚀 SUPREME BREAKOUT: Price smashed above Range High ({range_info['high']:.2f}) with high momentum.",
                            "confidence": 0.90
                        })
                # Rule B: Pure ZigZag Continuation (outside of range)
                elif m_state == "ZIGZAG_BULL" and not is_in_range_zone:
                    return await self._format_verdict({
                        "action": "BUY",
                        "reason": f"Supreme Continuation: {m_state} confirmed via V4.5 Engine.",
                        "confidence": context.confidence
                    })
            
            # BEARISH CASE
            if context.trend == "BEARISH" and not has_fatigue:
                if is_consolidation or is_in_range_zone:
                    if is_breaking_low and (has_vol_spike or high_velocity):
                        return await self._format_verdict({
                            "action": "SELL",
                            "reason": f"🚀 SUPREME BREAKOUT: Price dumped below Range Low ({range_info['low']:.2f}) with structural force.",
                            "confidence": 0.90
                        })
                elif m_state == "ZIGZAG_BEAR" and not is_in_range_zone:
                    return await self._format_verdict({
                        "action": "SELL",
                        "reason": f"Supreme Bearish Continuation: {m_state} confirmed.",
                        "confidence": context.confidence
                    })

        # 3. 🛡️ EXIT PROTOCOL (Sovereign Structural Break Law)
        if current_side != "NONE":
            # Rule A: The 50% Barrier (Absolute Trend Protector)
            # if not results.get('is_50_barrier_safe', True):
            #      return await self._format_verdict({
            #         "action": "EXIT", 
            #         "reason": "🛡️ SUPREME EXIT: 50% Structural Barrier Violation!", 
            #         "confidence": 1.0, 
            #         "is_exit": True
            #     })
            
            # Rule B: The 'Only Place' Structural Break (User Decree)
            # High-Speed Price Action detection (No confirmation delay)
            last_high_p = 0
            last_low_p = float('inf')
            
            highs = [s.price for s in swings if s.type == "HIGH"]
            lows = [s.price for s in swings if s.type == "LOW"]
            if highs: last_high_p = highs[-1]
            if lows: last_low_p = lows[-1]

            # 🟢 LONG EXIT: If price dips below last Low (Instant Break)
            if current_side == "LONG":
                if current_price < last_low_p:
                    return await self._format_verdict({
                        "action": "EXIT",
                        "reason": f"📉 INSTANT STRUCTURAL BREAK: Price ({current_price:.2f}) dipped below last Low ({last_low_p:.2f}).",
                        "confidence": 1.0,
                        "is_exit": True
                    })
                
                # Also check confirmed Swings
                last_s = swings[-1] if swings else None
                if last_s and last_s.structure == "LL":
                    return await self._format_verdict({
                        "action": "EXIT",
                        "reason": "🏛️ STRUCTURAL EXIT: Confirmed Lower Low (LL).",
                        "confidence": 1.0,
                        "is_exit": True
                    })

            # 🔴 SHORT EXIT: If price rips above last High (Instant Break)
            if current_side == "SHORT":
                if current_price > last_high_p:
                    return await self._format_verdict({
                        "action": "EXIT",
                        "reason": f"🚀 INSTANT STRUCTURAL BREAK: Price ({current_price:.2f}) smashed last High ({last_high_p:.2f}).",
                        "confidence": 1.0,
                        "is_exit": True
                    })
                
                last_s = swings[-1] if swings else None
                # if last_s and last_s.structure == "HH":
                #     return await self._format_verdict({
                #         "action": "EXIT",
                #         "reason": "🏛️ STRUCTURAL EXIT: Confirmed Higher High (HH).",
                #         "confidence": 1.0,
                #         "is_exit": True
                #     })

            # Rule C: Extreme Fatigue (Velocity Decay)
            # if context.fatigue_index > 0.7:
            #     return await self._format_verdict({
            #         "action": "EXIT", 
            #         "reason": f"⏳ PHYSICAL EXIT: Severe Chrono-Fatigue ({int(context.fatigue_index*100)}%).", 
            #         "confidence": 1.0, 
            #         "is_exit": True
            #     })

        return await self._format_verdict({"action": "HOLD", "reason": f"Supreme Scanning: {m_state} | Range_Zone: {is_in_range_zone}"})

    def _get_dynamic_range(self, swings: List[Any]) -> Optional[Dict]:
        if len(swings) < 4: return None
        last_swings = swings[-6:]
        highs = [s.price for s in last_swings if s.type == "HIGH"]
        lows = [s.price for s in last_swings if s.type == "LOW"]
        if not highs or not lows: return None
        return {"high": max(highs), "low": min(lows)}

    def _check_volume_climax(self, df: pd.DataFrame) -> bool:
        if 'volume' not in df.columns or len(df) < 20: return False
        avg_vol = df['volume'].rolling(20).mean().iloc[-1]
        return bool(df['volume'].iloc[-1] > (avg_vol * 2.0))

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
        self.logger.info(f"can_i_vote: {new_raw}")
        return new_raw
