# ==============================================================================
# 🛡️🔒 SOVEREIGN SEAL — محمي بموجب المرسوم السيادي
# ==============================================================================
# الملف    : Judge_Sovereign_V4_Supreme_V3_Pure.py
# الحالة   : ✅ SEALED — النسخة النقية المستعادة
# الإصدار  : V4.5 Supreme Pure — نسخة "الجوهر الهجومي"
# ==============================================================================

import pandas as pd
from typing import Dict, Any, List, Optional
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger
# from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import (
#     SwingMACD_Sovereign_V4,
#     MarketContext,
# )
from src.libraries.indicators.sovereign_engine.decision_engine import SovereignDecisionEngine


class Strategy_Judge_Sovereign_V6_gates(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign V4 Pure (The Lost Algorithm)

    This version is 100% identical to V2 but with the "Structure Strength" seal removed.
    It returns the judge to its original aggressive and profitable behavior.
    """

    # 1. إضافة دالة البناء المستقلة لتمرير الاسم، الإصدار، وناقل الرسائل

    def __init__(self, bus):
        super().__init__(name="Judge_Sovereign_V6_gates", version="V6.0", bus=bus)

    async def setup(self):
        self.vars = {
            "structural_tolerance": 0.0015,  # المستعاد من testA.py: 15 basis points
            "trend_armor_mult": 3.0,  # المستعاد من testA.py: Triple tolerance
            "retest_threshold": 0.005,  # المستعاد من testA.py: 0.5% buffer
            "volume_multiplier": 1.5,  # المستعاد من testA.py: Volume confirmation
        }
        self.debugger = get_debugger()
        # تمت إزالة تعريف sovereign و engine هنا لأن الحسابات تتم بالخارج
        self.required_timeframes = ["15m"]

        # 🧠 SOVEREIGN MEMORY: الذاكرة السيادية
        self.judicial_bias = "NEUTRAL"  # NEUTRAL, BULLISH, BEARISH
        self.last_reversal_event = None  # لتخزين سبب التحول الهيكلي
        self.logger.info(
            "[Sovereign_V5_Pure] 🚀 إطلاق النسخة V5 مع الذاكرة الهيكلية (Structural Reversal)."
        )

    async def get_verdict(
        self, symbol: str = None, my_pos: Dict = None, **kwargs
    ) -> Dict:
        position = my_pos or kwargs.get("position", {})
        current_side = position.get("side", "NONE")
        symbol = symbol or "BTCUSDT"

        from src.court2.data_warehouse import warehouse

        df = warehouse.get_df(symbol, "15m")

        if df is None or len(df) < 100:
            return await self._format_verdict(
                {"action": "HOLD", "reason": "Warmup...", "is_sideways": True},
                symbol,
                None
            )

        # ⚡ Sovereign Optimization: إعطاء القاضي آخر 300 شمعة لكن بدون حسابات
        # نستقبل المؤشرات الجاهزة لتجنب اختناق الـ 79 ثانية
        window_df_judge = df.tail(300)
        
        ind_results = kwargs.get("ind_results")
        if not ind_results:
            return await self._format_verdict(
                {
                    "action": "HOLD",
                    "reason": "Missing Indicator Results from Council",
                    "is_sideways": True,
                },
                symbol,
                None
            )
            
        context: MarketContext = ind_results.get("market_context")
        swings = ind_results.get("swings", [])
        
        # ⚠️ تمت إزالة self.engine.run لأنها مكلفة ولن تستخدم إلا للدخول (في المستقبل يتم نقلها للخارج أيضاً)
        engine_result = {}
        # self.logger.info(f"Engine result: {engine_result}")
        if not context:
            return await self._format_verdict(
                {
                    "action": "HOLD",
                    "reason": "Structural Analysis Failed (No Context)",
                    "is_sideways": True,
                },
                symbol,
                ind_results
            )

        current_price = float(df["close"].iloc[-1])
        m_state = context.state
        has_fatigue = context.chord_warning

        range_info = self._get_dynamic_range(swings)
        is_in_range_zone = False
        if range_info:
            is_in_range_zone = (current_price <= range_info["high"]) and (
                current_price >= range_info["low"]
            )

        is_breaking_high = range_info and (current_price > range_info["high"])
        is_breaking_low = range_info and (current_price < range_info["low"])

        has_vol_spike = self._check_volume_climax(
            df, multiplier=self.vars.get("volume_multiplier", 1.5)
        )
        high_velocity = context.structure_strength > 0.6

        tolerance = self.vars.get("structural_tolerance", 0.0)
        if (current_side == "LONG" and context.trend == "BULLISH") or (
            current_side == "SHORT" and context.trend == "BEARISH"
        ):
            tolerance *= self.vars.get("trend_armor_mult", 2.0)

        is_consolidation = any(
            x in m_state for x in ["RANGE", "FLAT", "CHOP", "UNDEFINED"]
        )

        # --- 🛡️ SOVEREIGN BIAS UPDATE (Logical Sync) ---
        if context.trend == "BULLISH" and self.judicial_bias == "BEARISH":
            self.judicial_bias = "NEUTRAL"  # Reset if trend confirms change



        # if current_side == "NONE":
        #     if engine_result["decision"] == "ENTER" and context.trend == "BULLISH":
        #         return await self._format_verdict({
        #             "action": "BUY",
        #             "reason": f"🤖 Sovereign Engine (Score: {engine_result['score']}/5) - {engine_result['narrative']}",
        #             "confidence": engine_result["confidence"]
        #         }, symbol)





        # --- ⚔️ THE SOVEREIGN GATES (ENTRY LOGIC) ---
        if current_side == "NONE":
            # 0. Gate Level 0: Range Sniper (The Fighter's 3-Point Law / Mean Reversion)
            # نتحقق إذا كان السوق فعلاً في منطقة تذبذب (Range) ولدينا معلومات النطاق السعري
            is_range = any(x in m_state for x in ["RANGE", "FLAT", "CHOP"])
            if is_range and range_info and len(swings) >= 3:
                # نحذر من التذبذب الوهمي بتطبيق "Sovereign Reversion Tolerance"
                sniper_tolerance = self.vars.get("retest_threshold", 0.005) # 0.5% buffer

                # حالة 1: السعر يلامس الدعم (قاع الرينج) ويرتد للأعلى (Sniper Sweep Up)
                distance_from_low = (current_price - range_info["low"]) / range_info["low"]
                if distance_from_low <= sniper_tolerance and distance_from_low >= 0:
                    return await self._format_verdict(
                        {"action": "BUY", "reason": f"🎯 Gate 0 - Range Sniper (Support Bounce): {current_price:.2f} bounced off Low {range_info['low']:.2f}", "confidence": 0.85},
                        symbol,
                        ind_results
                    )

                # حالة 2: السعر يلامس المقاومة (قمة الرينج) ويرتد للأسفل (Sniper Sweep Down)
                distance_from_high = (range_info["high"] - current_price) / range_info["high"]
                if distance_from_high <= sniper_tolerance and distance_from_high >= 0:
                     return await self._format_verdict(
                        {"action": "SELL", "reason": f"🎯 Gate 0 - Range Sniper (Resistance Reject): {current_price:.2f} rejected by High {range_info['high']:.2f}", "confidence": 0.85},
                        symbol,
                        ind_results
                    )

            # 1. Gate Level 1: Selective Range Veto (Smart Breakout Protection)
            if is_range:
                # 🛡️ SOVEREIGN CHECK: هل هناك كسر هيكلي قوي يتحدى التذبذب؟
                # نبحث في المخزن عن أحداث الكسر الهيكلي (BOS/MSS)
                bull_breaks = warehouse.get_events(symbol, "structure_break_bull", limit=5)
                bear_breaks = warehouse.get_events(symbol, "structure_break_bear", limit=5)
                recent_events = bull_breaks + bear_breaks
                
                has_high_conviction_break = False
                for ev in recent_events:
                    # في الفلاش باك، مجرد وجود الحدث من Uranus يعتبر تأكيداً كافياً
                    # (يمكن إضافة فحص للثقة إذا كانت متوفرة في الميتاداتا)
                    has_high_conviction_break = True
                    break

                if not has_high_conviction_break:
                    return await self._format_verdict(
                        {"action": "HOLD", "reason": f"Sovereign Veto: Range detected ({m_state}). Breakouts blocked unless High Conviction BOS.", "is_sideways": True},
                        symbol,
                        ind_results
                    )
                else:
                    self.logger.info(f"🔓 [Selective Veto] Range detected but Structural Break found. Passing to Level 2/3.")

            # 2. Gate Level 2: Reversal Memory (High Conviction)
            if context.trend == "BULLISH" and not has_fatigue and self.judicial_bias == "BULLISH":
                return await self._format_verdict(
                    {
                        "action": "BUY",
                        "reason": f"🚀 LONG %100: Structural Reversal Confirmed. Memory: {self.last_reversal_event}",
                        "confidence": 1.0,
                    },
                    symbol,
                    ind_results
                )

            # 3. Gate Level 3: Momentum Breakout (Zone Escape)
            retest_threshold = self.vars.get("retest_threshold", 0.005)
            if is_consolidation or is_in_range_zone:
                if context.trend == "BULLISH" and not has_fatigue and is_breaking_high:
                    distance_pct = (current_price - range_info["high"]) / range_info["high"]
                    if distance_pct <= retest_threshold and (has_vol_spike or high_velocity):
                        return await self._format_verdict(
                            {
                                "action": "BUY",
                                "reason": f"🚀 PURE SUPREME BREAKOUT: Price smashed High ({range_info['high']:.2f}).",
                                "confidence": 0.95,
                            },
                            symbol,
                            ind_results
                        )
                elif context.trend == "BEARISH" and not has_fatigue and self.judicial_bias != "BULLISH" and is_breaking_low:
                     distance_pct = (range_info["low"] - current_price) / range_info["low"]
                     if distance_pct <= retest_threshold and (has_vol_spike or high_velocity):
                         return await self._format_verdict(
                             {
                                 "action": "SELL",
                                 "reason": f"🚀 PURE SUPREME BREAKOUT: Price dumped below Low ({range_info['low']:.2f}).",
                                 "confidence": 0.95,
                             },
                             symbol,
                             ind_results
                         )

            # 4. Gate Level 4: Pure Continuation (Structural Anchor)
            if not is_in_range_zone:
                if context.trend == "BULLISH" and not has_fatigue and m_state == "ZIGZAG_BULL":
                    bull_breaks = warehouse.get_events(symbol, "structure_break_bull", limit=5)
                    fvg_events = warehouse.get_events(symbol, "order_block", limit=5)
                    active_events = bull_breaks + fvg_events
                    has_structural_confirm = any(
                        e.event_type.value in ["structure_break_bull", "order_block", "fvg_formed"] or 
                        (hasattr(e, "metadata") and e.metadata.get("uranus_type") in ["BOS", "MSS", "ZoneType.ORDER_BLOCK", "ZoneType.FVG"])
                        for e in active_events
                    )
                    if has_structural_confirm:
                        self.logger.info("BANDAR [Sovereign_V5_Pure] 🚀 Pure Continuation: {m_state} confirmed with structural anchor.")
                        return await self._format_verdict(
                            {"action": "BUY", "reason": f"Pure Continuation: {m_state} confirmed with structural anchor.", "confidence": context.confidence},
                            symbol,
                            ind_results
                        )

                elif context.trend == "BEARISH" and not has_fatigue and self.judicial_bias != "BULLISH" and m_state == "ZIGZAG_BEAR":
                    current_time = df.index[-1]
                    active_events = warehouse.get_events(symbol, timestamp=current_time)
                    has_structural_confirm = any(e.get("type") in ["BOS", "ZoneType.ORDER_BLOCK", "ZoneType.FVG"] for e in active_events)
                    if has_structural_confirm:
                         return await self._format_verdict(
                             {"action": "SELL", "reason": f"Pure Bearish Continuation: {m_state} confirmed with structural anchor.", "confidence": context.confidence},
                             symbol,
                             ind_results
                         )
                
                # Biased rejection
                elif self.judicial_bias == "BULLISH" and context.trend == "BEARISH":
                     self.logger.info("🚫 [REJECTED SELL] Stupid Trade Blocked: Judicial Memory is BULLISH.")

        # --- ⚔️ EXIT LOGIC (WITH MEMORY INJECTION) ---
        elif current_side != "NONE":
            last_high_p = 0
            last_low_p = float("inf")
            highs = [s.price for s in swings if s.type == "HIGH"]
            lows = [s.price for s in swings if s.type == "LOW"]
            if highs:
                last_high_p = highs[-1]
            if lows:
                last_low_p = lows[-1]

            if current_side == "LONG":
                exit_price_trigger = last_low_p * (1 - tolerance)
                if current_price < exit_price_trigger:
                    self.judicial_bias = "BEARISH"  # تحول الهيكل لهابط
                    self.last_reversal_event = "BOS DOWN / Price below Low"
                    return await self._format_verdict(
                        {
                            "action": "EXIT",
                            "reason": "📉 Pure Structural Exit: Price below Low. Judicial Bias: BEARISH",
                            "confidence": 1.0,
                            "is_exit": True,
                        },
                        symbol,
                        ind_results
                    )

            if current_side == "SHORT":
                prev_close_1 = df["close"].iloc[-2]
                prev_close_2 = df["close"].iloc[-3]

                exit_price_trigger = last_high_p * (1 + tolerance)
                if (
                    current_price > exit_price_trigger
                    and prev_close_1 > last_high_p
                    and prev_close_2 > last_high_p
                ):
                    # 🔥 THE REVERSAL MOMENT: عندما يخرج من بيع بسبب كسر قمة
                    self.judicial_bias = "BULLISH"  # تحول الهيكل لصاعد
                    self.last_reversal_event = "BOS UP / Double Close above High"
                    return await self._format_verdict(
                        {
                            "action": "EXIT",
                            "reason": "🚀 Pure Structural Exit: Price above High | Judicial Bias: BULLISH",
                            "confidence": 1.0,
                            "is_exit": True,
                        },
                        symbol,
                        ind_results
                    )

        return await self._format_verdict(
            {
                "action": "HOLD",
                "reason": f"Pure Scanning... (Bias: {self.judicial_bias})",
            },
            symbol,
            ind_results
        )

    def _get_dynamic_range(self, swings: List[Any]) -> Optional[Dict]:
        if len(swings) < 4:
            return None

        highs = [s.price for s in swings[-10:] if s.type == "HIGH"]
        lows = [s.price for s in swings[-10:] if s.type == "LOW"]

        if not highs or not lows:
            return None

        return {"high": max(highs), "low": min(lows)}

    def detect_trend_end(self, ctx):
        return (
            ctx.fatigue_index > 0.7
            and ctx.velocity < 0.2
            and ctx.efficiency < 0.4
            and ctx.retracement_ratio > 2.5
        )

    def detect_coil(self, ctx):
        return (
            ctx.velocity < 0.15
            and ctx.structure_strength < 0.4
            and abs(ctx.histogram) < 5
            and 0.5 < ctx.efficiency_score < 0.8
        )

    def detect_coil_2(self, row, avg_atr_30, avg_vol_30, std_hist_20):
        # تم إصلاح كارثة الـ Rolling بتمرير القيم المحسوبة مسبقاً
        atr_low = row.ATR < avg_atr_30
        volume_low = row.volume < avg_vol_30
        macd_flat = abs(row.histogram) < std_hist_20

        return atr_low and volume_low and macd_flat

    def detect_trend_end_2(self, ctx, row, prev_histogram):
        fatigue = ctx.fatigue_index > 0.65
        deep_pullback = ctx.retracement_ratio > 2.2
        # تم إصلاح الخطأ الرياضي: نقارن الماكد الحالي بالماكد السابق أو بمتوسط
        macd_weak = abs(row.histogram) < abs(prev_histogram) * 0.5 

        return fatigue and deep_pullback and macd_weak

    def sovereign_score(self, ctx, row, avg_atr, avg_vol):
        score = 0
        
        if ctx.structure_strength > 0.6:
            score += 1
            
        # تم استبدال المقارنة المستحيلة الذاتية بالمقارنة مع المتوسط العادل
        if row.ATR > avg_atr:
            score += 1
            
        if row.volume > avg_vol * 1.5: # تأكيد سيولة قوية
            score += 1
        
        if ctx.fatigue_index < 0.6:
            score += 1
        
        if abs(row.histogram) > 0:
            score += 1

        return score

    def breakout_after_coil(self, row, avg_atr_10, avg_vol_20, std_hist_20):
        # تم إصلاح استدعاء Rolling ليتم تمرير المتغيرات المحسوبة مسبقاً لتفادي بطء النظام
        atr_expand = row.ATR > avg_atr_10
        volume_spike = row.volume > avg_vol_20 * 1.5
        macd_expand = abs(row.histogram) > std_hist_20 * 2.0

        return atr_expand and volume_spike and macd_expand

    def _check_volume_climax(
            self,
            df: pd.DataFrame,
            multiplier: float = 2.0) -> bool:
        if "volume" not in df.columns or len(df) < 20:
            return False

        avg_vol = df["volume"].rolling(20).mean().iloc[-1]
        return bool(df["volume"].iloc[-1] > (avg_vol * multiplier))

    async def _format_verdict(self, details: Dict, symbol: str = None, ind_results: Dict = None) -> Dict:
        raw = {
            "direction": details.get("action", "WAIT"),
            "confidence": details.get("confidence", 0),
            "comment": details.get("reason", ""),
            "is_exit": details.get("is_exit", False),
            "is_sideways": details.get("is_sideways", False),
        }
        return await self.can_i_vote(raw, symbol, ind_results)
