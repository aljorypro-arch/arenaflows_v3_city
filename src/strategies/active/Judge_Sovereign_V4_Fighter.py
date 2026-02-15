import asyncio
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2, MarketContext

class Strategy_Judge_Sovereign_V4_Fighter(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign V4 Fighter (3-Point Range Edition)
    Implements Dynamic Range Discovery using EXACTLY 3 SwingMACD points.
    Activates specifically after Wave 5/C completions.
    Requires 2*Volume Breakout conviction.
    """
    
    async def setup(self):
        self.vars = {}
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign_V2(debug=False)
        self.required_timeframes = ['15m']
        self.logger.info(f'[Sovereign_V4_Fighter] 🛡️ تم إطلاق القاضي (V4) بالرينج الثلاثي.')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Decision engine with 3-Point Discovery & Volume Spike (2*V).
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        
        df = self.get_df()
        if df is None or len(df) < 200:
            return await self._format_verdict({"action": "HOLD", "reason": "Warmup Age (200 Required)", "is_sideways": True})

        # 🧠 Calculate Core Indicators
        results = self.sovereign.calculate(df, output_format='dataclass', include_waves=True)
        swings = results.get('swings', [])
        context: MarketContext = results.get('market_context')
        
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Analysis Error", "is_sideways": True})

        # 🧠 OFFICIAL SOVEREIGN TREND (Consensus with Filter)
        sov_analysis = self.get_swing_analysis()
        
        intent = context.market_intent
        trend = sov_analysis.get("trend", context.trend)
        confidence = context.confidence
        current_price = df['close'].iloc[-1]
        has_vol_spike = self._check_volume_climax(df)
        
        # 📏 3-Point Range Discovery (MANUAL PROGRAMMING THOUGHT)
        range_info = self._get_3point_range(swings)
        is_in_range = False
        if range_info:
            is_in_range = (current_price <= range_info['high']) and (current_price >= range_info['low'])

        # --- 🛡️ SOVEREIGN QUALITY & SWEEP SENSORS (The Wisdom of Sweep Judge) ---
        quality_score = 0.0
        is_high_quality = False
        sweep_report = {}

        if len(swings) >= 3:
            # P3 is the latest confirmed swing
            p3 = swings[-1]
            s_type = p3.type
            
            # Find the previous swing of the SAME type (P1)
            p1 = None
            for i in range(len(swings) - 2, -1, -1):
                if swings[i].type == s_type:
                    p1 = swings[i]
                    break
            
            if p1:
                if s_type == "HIGH":
                    # Condition 1: Price Sweep (P3 exceeds P1)
                    is_sweep = p3.price > p1.price
                    # Condition 2: Bearish Divergence (P3 hist < P1 hist - less momentum)
                    is_divergent = p3.histogram < p1.histogram
                    # Condition 3: Rejection (Price already falling from P3)
                    is_rejected = current_price < p3.price
                    
                    if is_sweep and is_divergent and is_rejected:
                        # CALCULATE SOVEREIGN QUALITY
                        # 1. Divergence Depth (0-40)
                        div_strength = 0
                        if p1.histogram != 0:
                            div_strength = (1 - (p3.histogram / p1.histogram)) * 40
                        
                        # 2. Volume Exhaustion (0-20)
                        avg_vol = df['volume'].tail(50).mean()
                        vol_at_p3 = df['volume'].iloc[p3.index] if p3.index < len(df) else df['volume'].iloc[-1]
                        vol_score = 20 if vol_at_p3 < avg_vol else (avg_vol / vol_at_p3) * 20
                        
                        # 3. Velocity (0-40) - Normalized to BTC context
                        # Time Distance (t) - The missing link
                        time_dist = max(1, len(df) - 1 - p3.index)
                        price_dist = abs(current_price - p3.price)
                        velocity_score = min(40, (price_dist / time_dist) * (1000 / current_price * 100))
                        
                        quality_score = min(100, div_strength + vol_score + velocity_score)
                        is_high_quality = quality_score > 60
                        
                        sweep_report = {
                            "quality": round(quality_score, 2),
                            "div": round(div_strength, 2),
                            "vol": round(vol_score, 2),
                            "vel": round(velocity_score, 2),
                            "t": time_dist
                        }

                # --- Scenario B: Bullish Sweep (Liquidity Grab at Bottom) ---
                elif s_type == "LOW":
                    # Condition 1: Price Sweep (P3 lower than P1)
                    is_sweep = p3.price < p1.price
                    # Condition 2: Bullish Divergence (P3 hist > P1 hist)
                    is_divergent = p3.histogram > p1.histogram
                    # Condition 3: Rejection (Price already rising from P3)
                    is_rejected = current_price > p3.price
                    
                    if is_sweep and is_divergent and is_rejected:
                        # CALCULATE SOVEREIGN QUALITY
                        # 1. Divergence Depth (0-40)
                        div_strength = 0
                        if p1.histogram != 0:
                            div_strength = (1 - (p3.histogram / p1.histogram)) * 40
                        
                        # 2. Volume Exhaustion (0-20)
                        avg_vol = df['volume'].tail(50).mean()
                        vol_at_p3 = df['volume'].iloc[p3.index] if p3.index < len(df) else df['volume'].iloc[-1]
                        vol_score = 20 if vol_at_p3 < avg_vol else (avg_vol / vol_at_p3) * 20
                        
                        # 3. Velocity (0-40) - Normalized to BTC context
                        # Time Distance (t) - The missing link
                        time_dist = max(1, len(df) - 1 - p3.index)
                        price_dist = abs(current_price - p3.price)
                        velocity_score = min(40, (price_dist / time_dist) * (1000 / current_price * 100))
                        
                        quality_score = min(100, div_strength + vol_score + velocity_score)
                        is_high_quality = quality_score > 60
                        
                        sweep_report = {
                            "quality": round(quality_score, 2),
                            "div": round(div_strength, 2),
                            "vol": round(vol_score, 2),
                            "vel": round(velocity_score, 2),
                            "t": time_dist
                        }

        # --- ⚔️ V4 ACTION LOGIC ---
        
        if current_side == "NONE":
            # ⛔ PROTECTION: Activated specifically after Major Wave Events (Wave 5 / Wave C)
            major_event = (intent == "Wave 5 Complete" or intent == "Wave C Complete")
            
            # --- 🧩 PRE-CALCULATE BASE QUALITY (If no sweep found) ---
            if quality_score == 0:
                # Use Velocity to give some "Conviction" context even without a sweep
                price_dist = abs(current_price - df['close'].iloc[-5]) 
                velocity = (price_dist / 5) * (1000 / current_price * 100)
                quality_score = min(45, velocity * 2.5) # Max 45% for non-sweep breakouts

            if major_event or is_in_range:
                # 1. We have a valid 3-point range
                if range_info:
                    # Still Inside -> Wait
                    if is_in_range:
                        msg = f"⚖️ [Internal: RANGE_DISCOVERY] | intent={intent} | Range [{range_info['low']:.2f}-{range_info['high']:.2f}] (3 Points) confirmed. Qual: {quality_score:.1f}%"
                        return await self._format_verdict({
                            "action": "HOLD", 
                            "reason": msg, 
                            "is_sideways": True,
                            "internal_classification": "RANGE_DISCOVERY"
                        })
                    
                    # --- ⚖️ SOVEREIGN WAVE ENTRY EQUATION (Str x Vol x Vel) ---
                    struct = self._detect_structure_alignment(swings, current_price, trend)
                    s_class = struct.get("classification", "DISCOVERY")
                    is_bos = "BOS" in s_class
                    is_choch = "CHoCH" in s_class
                    is_mss = "MSS" in s_class
                    is_squeeze = s_class == "SMC_CONSOLIDATION"
                    
                    # Seal 3: Velocity (Momentum)
                    vel_score = sweep_report.get('vel', quality_score)
                    is_fast_departure = vel_score > 30 

                    # --- BREAKOUT DIRECTION: BUY ---
                    if current_price > range_info['high']: 
                        # Protection: Against Counter-Trend in Bear Market
                        if trend == "BEARISH" and not (is_choch or is_mss):
                            msg = f"🚫 [Sovereign: BEAR_TRAP] | Qual {quality_score:.1f}% | الترند هابط - لا يوجد تحول هيكلي. رفض الدخول."
                            return await self._format_verdict({
                                "action": "HOLD", 
                                "reason": msg, 
                                "is_sideways": True,
                                "internal_classification": "BEAR_MARKET_TRAP"
                            })

                        # --- 🔱 EQUATION EXECUTION (معادلة الدخول مع الموجة) ---
                        # Entry = Str (CHoCH/BOS) * Vol (has_vol_spike) * Vel (is_fast_departure)
                        
                        target_quality = 60 if (is_choch or is_mss) else 45
                        
                        if quality_score >= target_quality and has_vol_spike and is_fast_departure:
                            return await self._format_verdict({
                                "action": "BUY",
                                "reason": f"🔱 [معادلة الدخول مع الموجة] | {s_class} | القوة: {has_vol_spike} | السرعة: {is_fast_departure} | دخول وبقوة.",
                                "confidence": 0.98 if (is_choch or is_squeeze) else 0.85,
                                "internal_classification": s_class
                            })
                        else:
                            # Detailed rejection for debugging
                            if not has_vol_spike: reason = "نقص في القوة (Volume Equation)"
                            elif not is_fast_departure: reason = "نقص في الاندفاع (Velocity Equation)"
                            else: reason = "نقص في الجودة الهيكلية"
                            
                            msg = f"🚫 [Sovereign: REJECTED] | {s_class} | Qual {quality_score:.1f}% | {reason}."
                            return await self._format_verdict({
                                "action": "HOLD", 
                                "reason": msg, 
                                "is_sideways": True,
                                "internal_classification": "EQUATION_FAILURE"
                            })
                    
                    # --- BREAKOUT DIRECTION: SELL ---
                    if current_price < range_info['low']: 
                        # Protection: Against Counter-Trend in Bull Market
                        if trend == "BULLISH" and not (is_choch or is_mss):
                            msg = f"🚫 [Sovereign: BULL_NOISE] | Qual {quality_score:.1f}% | الترند صاعد - لا يوجد تحول هيكلي. رفض الكسر."
                            return await self._format_verdict({
                                "action": "HOLD", 
                                "reason": msg, 
                                "is_sideways": True,
                                "internal_classification": "BULL_RUN_NOISE"
                            })

                        # --- 🔱 EQUATION EXECUTION (معادلة الدخول مع الموجة) ---
                        target_quality = 60 if (is_choch or is_mss) else 45
                        if quality_score >= target_quality and has_vol_spike and is_fast_departure:
                            return await self._format_verdict({
                                "action": "SELL",
                                "reason": f"🔱 [معادلة الدخول مع الموجة] | {s_class} | القوة: {has_vol_spike} | السرعة: {is_fast_departure} | دخول وبقوة.",
                                "confidence": 0.98 if (is_choch or is_squeeze) else 0.85,
                                "internal_classification": s_class
                            })
                        else:
                            if not has_vol_spike: reason = "نقص في القوة (Volume Equation)"
                            elif not is_fast_departure: reason = "نقص في الاندفاع (Velocity Equation)"
                            else: reason = "نقص في الجودة الهيكلية"
                            
                            msg = f"🚫 [Sovereign: REJECTED] | {s_class} | Qual {quality_score:.1f}% | {reason}."
                            return await self._format_verdict({
                                "action": "HOLD", 
                                "reason": msg, 
                                "is_sideways": True,
                                "internal_classification": "EQUATION_FAILURE"
                            })

                # 2. Discovery Pending
                reason = f"⏳ [Gathering Wisdom] | {intent} Detected. Building 3-Point Range for Range Discovery..."
                i_class = "GATHERING_WISDOM"
                if range_info:
                    reason = f"⏳ [Range Lock] | {intent} | Range {range_info['low']:.2f}-{range_info['high']:.2f} Confirmed. Qual: {quality_score:.1f}%. Conviction (V/Q) required."
                    i_class = "RANGE_LOCK"
                
                return await self._format_verdict({
                    "action": "HOLD", 
                    "reason": reason, 
                    "is_sideways": True,
                    "internal_classification": i_class
                })

            # Nitro Continuation (Standard V2/V3 Behavior)
            if "Developing" in intent and confidence > 0.60:
                action = "BUY" if trend == "BULLISH" else "SELL"
                return await self._format_verdict({
                    "action": action,
                    "reason": f"🚀 [Nitro Expansion] | {intent} | Qual: {quality_score:.1f}%",
                    "confidence": max(confidence, 0.75),
                    "internal_classification": "NITRO_EXPANSION"
                })

        # --- EXIT LOGIC ---
        if current_side == "LONG":
            if intent == "Wave 5 Complete":
                return await self._format_verdict(details={
                    "action": "SELL", 
                    "reason": "⚖️ [Exit: LONG] | V4 Wave 5 Discovery Phase", 
                    "is_exit": True, 
                    "confidence": 1.0, 
                    "is_sideways": True,
                    "internal_classification": "EXIT_WAVE_5"
                })
        elif current_side == "SHORT":
            if intent == "Wave C Complete":
                return await self._format_verdict(details={
                    "action": "BUY", 
                    "reason": "⚖️ [Exit: SHORT] | V4 Wave C Discovery Phase", 
                    "is_exit": True, 
                    "confidence": 1.0, 
                    "is_sideways": True,
                    "internal_classification": "EXIT_WAVE_C"
                })

        return await self._format_verdict(details={
            "action": "HOLD", 
            "reason": f"📡 [Scanning: Sovereign Horizon] | Qual {quality_score:.1f}% | v={sweep_report.get('vel', 0):.1f} | t={sweep_report.get('t', 0)}", 
            "is_sideways": self._is_sideways_v4(df),
            "internal_classification": "SCANNING"
        })

    # --- 🛠️ V4 UTILITIES ---

    def _get_3point_range(self, swings: List[Any]) -> Optional[Dict]:
        """Discovery logic: takes EXACTLY the last 3 swing points to find a price floor/ceiling."""
        if len(swings) < 3: return None
        
        last_3 = swings[-3:] # Use exactly 3 points
        highs = [s.price for s in last_3 if s.type == "HIGH"]
        lows = [s.price for s in last_3 if s.type == "LOW"]
        
        if not highs or not lows: return None
        
        return {
            "high": max(highs),
            "low": min(lows),
            "points": 3
        }

    def _check_volume_climax(self, df: pd.DataFrame) -> bool:
        """Detect volume spikes (2x average)"""
        if 'volume' not in df.columns or len(df) < 20: return False
        avg_vol = df['volume'].rolling(20).mean().iloc[-1]
        return bool(df['volume'].iloc[-1] > (avg_vol * 2.0))

    def _is_sideways_v4(self, df: pd.DataFrame) -> bool:
        if len(df) < 20: return False
        recent = df['close'].tail(20)
        price_range = recent.max() - recent.min()
        avg_price = recent.mean()
        range_pct = (price_range / avg_price) * 100 if avg_price > 0 else 0
        return range_pct < 1.0

    def _detect_structure_alignment(self, swings: List[Any], current_price: float, trend: str) -> Dict[str, Any]:
        """
        ⚖️ SOVEREIGN STRUCTURE ALIGNMENT (CHoCH / BOS / MSS)
        يحدد ما إذا كان الاختراق استمرارياً (BOS) أو تغييراً في الطابع (CHoCH) أو تحولاً هيكلياً (MSS).
        """
        if len(swings) < 3:
            return {"classification": "DISCOVERY_PHASE"}

        last_3 = swings[-3:]
        # P3: swings[-1], P2: swings[-2], P1: swings[-3]
        p3, p2, p1 = last_3[2], last_3[1], last_3[0]

        # --- 🔱 SQUEEZE DETECTION (Smart Money Positioning) ---
        if len(swings) >= 4:
            highs = [s for s in swings[-4:] if s.type == "HIGH"]
            lows = [s for s in swings[-4:] if s.type == "LOW"]
            if len(highs) >= 2 and len(lows) >= 2:
                h_range = abs(highs[1].price - highs[0].price) / highs[0].price
                l_range = abs(lows[1].price - lows[1].price) / lows[0].price
                if h_range < 0.008 and l_range < 0.008:
                    return {"classification": "SMC_CONSOLIDATION"}

        # --- التصنيف الهيكلي ---
        classification = "TRADING_RANGE"
        
        # --- BUY SIDE ---
        if current_price > (p3.price if p3.type == "HIGH" else p2.price):
            if trend == "BULLISH":
                classification = "BOS_CONTINUATION"
            elif trend == "BEARISH":
                # First Break of HL in Bearish Trend = CHoCH
                classification = "CHoCH_REVERSAL"
        
        # --- SELL SIDE ---
        if current_price < (p3.price if p3.type == "LOW" else p2.price):
            if trend == "BEARISH":
                classification = "BOS_CONTINUATION"
            elif trend == "BULLISH":
                # First Break of HL in Bullish Trend = CHoCH
                classification = "CHoCH_REVERSAL"

        return {"classification": classification}

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'is_exit': details.get('is_exit', False),
            'is_sideways': details.get('is_sideways', False),
            'bypass_trend_filter': details.get('bypass_trend_filter', False),
            'internal_classification': details.get('internal_classification', 'SCANNING')
        }
        return await self.can_i_vote(raw, symbol)
