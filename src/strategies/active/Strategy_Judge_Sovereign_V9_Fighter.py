import asyncio
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2, MarketContext

class Strategy_Judge_Sovereign_V9_Fighter(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign V9 Fighter (The Mother Range Protocol)
    The ultimate post-Wave 5 range authority.
    Anchors to major wave completions, locks a 'Mother Range', 
    and executes with 2x Volume + Structural Departure (CHoCH/MSS).
    """
    
    async def setup(self):
        self.vars = {
            "mother_range": None, # {high, low, anchor_index, anchor_type}
            "internal_swings": 0,
            "last_wave_event": None,
            "current_side": "NONE" # Track position state for Observer mode
        }
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign_V2(debug=False)
        self.required_timeframes = ['15m']
        self.logger.info(f'[Sovereign_V9_Fighter] 🛡️ تم إطلاق قاضي الرينج الأم (V9).')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Matrix logic: Wave 5 -> Range Lock -> Wait -> Equation Breakout.
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        self.vars["current_side"] = current_side # Sync for _format_verdict override

        
        df = self.get_df()
        if df is None or len(df) < 200:
            return await self._format_verdict({"action": "HOLD", "reason": "Warmup Age (200 Required)", "is_sideways": True})

        # 🧠 Analyze Structure
        results = self.sovereign.calculate(df, output_format='dataclass', include_waves=True)
        swings = results.get('swings', [])
        context: MarketContext = results.get('market_context')
        
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Analysis Error", "is_sideways": True})

        current_price = df['close'].iloc[-1]
        intent = context.market_intent
        trend = context.trend

        # --- 🛡️ MOTHER RANGE PROTOCOL ---
        
        # 1. Update State based on Wave Events
        is_major_peak = (intent == "Wave 5 Complete" or intent == "Wave C Complete")
        if is_major_peak:
            self.vars["last_wave_event"] = intent
            # Reset range to capture a NEW Mother Range
            self.vars["mother_range"] = None
            self.vars["internal_swings"] = 0

        # 2. Lock Mother Range (Needs 1 High POINT IN SwingMACD + Low POINT IN SwingMACD
        if not self.vars["mother_range"] and self.vars["last_wave_event"]:
            m_range = self._lock_mother_range(swings)
            if m_range:
                self.vars["mother_range"] = m_range
                self.logger.info(f"⚖️ [V9: Mother Range LOCKED] {m_range['low']:.2f} - {m_range['high']:.2f}")

        # 3. Decision Logic
        if current_side == "NONE":
            m_range = self.vars["mother_range"]
            
            if m_range:
                # --- INSIDE THE MOTHER RANGE ---
                is_in_range = (current_price <= m_range['high']) and (current_price >= m_range['low'])
                
                if is_in_range:
                    # Count internal validation points
                    swings_count = len([s for s in swings if s.index > m_range['anchor_index']])
                    self.vars["internal_swings"] = swings_count
                    
                    msg = f"⚖️ [النطاق السيادي الأم] | {self.vars['last_wave_event']} | انتظر الكسر. نقاط داخلية: {swings_count}"
                    return await self._format_verdict({
                        "action": "HOLD", 
                        "reason": msg, 
                        "is_sideways": True,
                        "internal_classification": f"MOTHER_RANGE_WAIT_{swings_count}"
                    })

                # --- 🚀 BREAKOUT EXECUTION (The Wave Entry Equation) ---
                has_vol_spike = self._check_volume_climax(df) # 2x Volume
                vel_score = self._calculate_velocity(df, swings)
                struct = self._detect_structure_alignment(swings, current_price, trend)
                s_class = struct.get("classification", "DISCOVERY")
                
                # --- ⚖️ THE TRUTH LAYER (Structural Compression) ---
                is_compressed = self._check_compression(swings)
                is_expansion = self._check_expansion_power(swings)
                
                is_fast = vel_score > 30
                is_structural = "CHoCH" in s_class or "BOS" in s_class or "MSS" in s_class
                
                # Check Direction (Absolute Breakout Requirement)
                is_up = current_price > (m_range['high'] * 1.0005) 
                is_down = current_price < (m_range['low'] * 0.9995)

                # --- ⚖️ SOVEREIGN DIRECTIONAL LOCK ---
                allowed_action = "NONE"
                if self.vars["last_wave_event"] == "Wave 5 Complete":
                    allowed_action = "SELL"
                elif self.vars["last_wave_event"] == "Wave C Complete":
                    allowed_action = "BUY"

                if (is_up or is_down) and is_structural and has_vol_spike and is_fast:
                    action = "BUY" if is_up else "SELL"
                    
                    if action != allowed_action:
                        msg = f"🚫 [حظر سيادي] | محاولة {'شراء' if action == 'BUY' else 'بيع'} غير مسموحة بعد {self.vars['last_wave_event']}."
                        return await self._format_verdict({
                            "action": "HOLD", "reason": msg, "is_sideways": True, "internal_classification": "DIRECTIONAL_LOCK_ENFORCED"
                        })

                    # --- ⚖️ EXPANSION VALIDATOR (The Gatekeeper) ---
                    # We only enter if we see a TRUE EXPANSION (Wave length > Range waves)
                    if not is_expansion:
                         return await self._format_verdict({
                            "action": "HOLD", 
                            "reason": "📡 [Expansion Check] | كسر باندفاع مفاجئ. ننتظر تأكيد طول الموجة (Expansion) لضمان عدم وجود سحب سيولة (Sweep).", 
                            "is_sideways": True,
                            "internal_classification": "WAITING_FOR_EXPANSION"
                        })

                    conviction = "دخول وبقوة" 
                    final_conf = 0.99 if is_compressed else 0.98
                    compression_msg = " [⚠️ TRUE_COMPRESSION detected - الهروب الهائل]" if is_compressed else ""
                    
                    return await self._format_verdict({
                        "action": action,
                        "reason": f"🚀 [Sovereign V9: {conviction}]{compression_msg} | {s_class} | تم الهروب السريع من الرينج بنجاح. القوة والسرعة مؤكدة.",
                        "confidence": final_conf,
                        "bypass_trend_filter": True, 
                        "internal_classification": "MOTHER_RANGE_BREAKOUT"
                    })
                elif is_up or is_down:
                    # Reject weak breakout or wrong direction
                    reason = "نقص في القوة (Volume)" if not has_vol_spike else "نقص في الاندفاع (Velocity)"
                    return await self._format_verdict({
                        "action": "HOLD", 
                        "reason": f"🚫 [V9: كسر كاذب] | {reason}. ننتظر الهروب الصاروخي.", 
                        "is_sideways": True,
                        "internal_classification": "FAKE_BREAKOUT"
                    })

        # Standard Exit Logic (Inherited from V4 logic)
        if current_side == "LONG" and intent == "Wave 5 Complete":
            return await self._format_verdict(details={"action": "SELL", "reason": "⚖️ [Exit: LONG] | V9 Peak Detected", "is_exit": True, "confidence": 1.0, "internal_classification": "EXIT_W9"})
        elif current_side == "SHORT" and intent == "Wave C Complete":
            return await self._format_verdict(details={"action": "BUY", "reason": "⚖️ [Exit: SHORT] | V9 Bottom Detected", "is_exit": True, "confidence": 1.0, "internal_classification": "EXIT_W9"})

        # --- 🛡️ THE LAW OF ABSOLUTE WAIT ---
        # If we just had a major wave event, we MUST wait for the Mother Range.
        # No 'Nitro' or 'Bottom Hunt' allowed until the Mother Range is broken.
        if self.vars["last_wave_event"] and not self.vars["mother_range"]:
             return await self._format_verdict(details={
                "action": "HOLD", 
                "reason": f"📡 [Discovery: Mother Range] | {self.vars['last_wave_event']} | بانتظار قفل حدود النطاق السيادي.", 
                "is_sideways": True,
                "internal_classification": "RANGE_DISCOVERY"
            })

        # Nitro Expansion (Only allowed if NO Mother Range context exists)
        if not self.vars.get("last_wave_event") and "Developing" in intent and context.confidence > 0.65:
            action = "BUY" if trend == "BULLISH" else "SELL"
            return await self._format_verdict({
                "action": action,
                "reason": f"🚀 [V9 Nitro] | {intent}",
                "confidence": 0.85,
                "internal_classification": "NITRO_W9"
            })

        return await self._format_verdict(details={
            "action": "HOLD", 
            "reason": "📡 [Scanning: Mother Range Horizon]", 
            "is_sideways": True,
            "internal_classification": "SCANNING"
        })

    # --- 🛠️ V9 UTILITIES ---

    def _lock_mother_range(self, swings: List[Any]) -> Optional[Dict]:
        """Locks the range based on the first High/Low combo after a major event."""
        if len(swings) < 2: return None
        
        last_2 = swings[-2:]
        has_high = any(s.type == "HIGH" for s in last_2)
        has_low = any(s.type == "LOW" for s in last_2)
        
        if has_high and has_low:
            return {
                "high": max(s.price for s in last_2),
                "low": min(s.price for s in last_2),
                "anchor_index": last_2[-1].index,
                "anchor_type": last_2[-1].type
            }
        return None

    def _check_volume_climax(self, df: pd.DataFrame) -> bool:
        if 'volume' not in df.columns or len(df) < 20: return False
        avg_vol = df['volume'].rolling(20).mean().iloc[-1]
        return bool(df['volume'].iloc[-1] > (avg_vol * 2.0))

    def _calculate_velocity(self, df: pd.DataFrame, swings: List[Any]) -> float:
        if not swings: return 0
        p3 = swings[-1]
        time_dist = max(1, len(df) - 1 - p3.index)
        price_dist = abs(df['close'].iloc[-1] - p3.price)
        current_price = df['close'].iloc[-1]
        return (price_dist / time_dist) * (1000 / current_price * 100)

    def _detect_structure_alignment(self, swings: List[Any], current_price: float, trend: str) -> Dict[str, Any]:
        if len(swings) < 3: return {"classification": "DISCOVERY"}
        last_3 = swings[-3:]
        p3, p2 = last_3[2], last_3[1]
        
        classification = "TRADING_RANGE"
        if current_price > (p3.price if p3.type == "HIGH" else p2.price):
            classification = "BOS_CONTINUATION" if trend == "BULLISH" else "CHoCH_REVERSAL"
        elif current_price < (p3.price if p3.type == "LOW" else p2.price):
            classification = "BOS_CONTINUATION" if trend == "BEARISH" else "CHoCH_REVERSAL"
            
        return {"classification": classification}

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'is_exit': details.get('is_exit', False),
            'is_sideways': details.get('is_sideways', False),
            'internal_classification': details.get('internal_classification', 'SCANNING')
        }
        # Add Mother Range data if available
        if 'mother_range' in details:
            raw['mother_range'] = details['mother_range']
            
        # --- ⚖️ SOVEREIGN OBSERVER OVERRIDE ---
        # If in a trade, force HOLD but preserve the original analysis reason with a prefix.
        current_side = self.vars.get("current_side", "NONE")
        if current_side != "NONE":
            raw['direction'] = "HOLD"
            raw['comment'] = f"أنا في صفقة ({current_side}) وأرى أن: {raw['comment']}"
            raw['internal_classification'] = "OBSERVER_MODE"

        return await self.can_i_vote(raw, symbol)

    def _check_compression(self, swings: List[Any]) -> bool:
        """⚖️ The Truth Layer: Detects structural coiling (Wave Contraction)."""
        if len(swings) < 4: return False
        
        # Calculate wave lengths (absolute price diff between swings)
        lengths = []
        for i in range(len(swings) - 4, len(swings)):
            if i > 0:
                lengths.append(abs(swings[i].price - swings[i-1].price))
        
        if len(lengths) < 3: return False
        
        # Calculate decays (length / previous_length)
        decays = []
        for i in range(1, len(lengths)):
            d = lengths[i] / lengths[i-1] if lengths[i-1] > 0 else 1
            decays.append(d)
            
        # Truth condition: two consecutive waves are shorter than predecessors
        if len(decays) < 2: return False
        
        return bool(decays[-1] < 1 and decays[-2] < 1)

    def _check_expansion_power(self, swings: List[Any]) -> bool:
        """⚖️ Range Break Validator: Ensures breakout is an Expansion, not a Sweep."""
        if len(swings) < 4: return False
        
        # Current 'confirmed' wave just finished
        # last_wave = swings[-1] to swings[-2]
        new_length = abs(swings[-1].price - swings[-2].price)
        
        # Range waves were the two before it
        range_max = max(
            abs(swings[-2].price - swings[-3].price),
            abs(swings[-3].price - swings[-4].price)
        )
        
        # Condition: New wave is strictly longer than preceding range waves
        return new_length > range_max
