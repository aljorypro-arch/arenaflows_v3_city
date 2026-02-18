import asyncio
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2, MarketContext

class Strategy_Judge_Sovereign_V3_Fighter(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign V3 Fighter (Elite Range Edition)
    Implements Dynamic Range Discovery using SwingMACD points.
    Requires 2*Volume Breakout for conviction.
    Powered by Sovereign V3 (Al-Wetra Engine).
    """
    
    async def setup(self):
        self.vars = {}
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign_V2(debug=False)
        self.required_timeframes = ['15m']
        self.logger.info(f'[Sovereign_V3_Fighter] 🚀 تم إطلاق قاضي النطاق الديناميكي (V3).')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Decision engine with Dynamic Range Discovery & Volume Spike (2*V).
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        
        df = self.get_df()
        if df is None or len(df) < 200:
            return await self._format_verdict({"action": "HOLD", "reason": "Warmup Era...", "is_sideways": True})

        # 🧠 Calculate Core Indicators
        results = self.sovereign.calculate(df, output_format='dataclass', include_waves=True)
        swings = results.get('swings', [])
        context: MarketContext = results.get('market_context')
        
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Sovereign Analysis Failed", "is_sideways": True})

        # 👑 COMPATIBILITY: V2 fallback for 'state'
        m_state = getattr(context, 'state', 'UNDEFINED')
        if m_state == "UNDEFINED":
            # Map V2 patterns to V3 states
            wave_p = getattr(context, 'wave', '').upper()
            if "IMPULSE" in wave_p:
                m_state = "ZIGZAG_BULL" if context.trend == "BULLISH" else "ZIGZAG_BEAR"
            elif "CORRECTION" in wave_p:
                m_state = "RANGE_CHOP"
            else:
                m_state = "ZIGZAG_BULL" if context.trend == "BULLISH" else "ZIGZAG_BEAR" # Aggressive default for V2

        # 📏 Dynamic Range Discovery (Manual Logic)
        range_info = self._get_dynamic_range(swings) # {high, low, center}
        is_in_range = False
        current_price = df['close'].iloc[-1]
        
        if range_info:
            is_in_range = (current_price <= range_info['high']) and (current_price >= range_info['low'])

        # 🔊 Volume Conviction Filter (2*X)
        has_vol_spike = self._check_volume_climax(df)
        
        intent = context.market_intent
        trend = context.trend
        confidence = context.confidence
        sideways_market = self._is_sideways_v3(df)

        # --- ⚔️ V3 ACTION LOGIC (AL-WETRA POWERED) ---
        
        # 0. 🏛️ DYNAMIC RANGE SUPREMACY (The Judge's Gavel)
        # If the Judge manually calculates a range, it overrides specific signals
        if is_in_range and range_info:
             # Check for Breakouts FIRST
             # ... (We will use the strict breakout logic here if needed, but for now HOLD inside)
             
             # If strictly inside (not breaking out), we HOLD
             # Unless we have a massive sovereign alert? No, Range is Range.
             # 🛑 STRICT RULE: NO TRADING INSIDE DYNAMIC RANGE
             return await self._format_verdict({
                 "action": "HOLD",
                 "reason": f"🛡️ Judge Decree: Inside Dynamic Range [{range_info['low']:.2f} - {range_info['high']:.2f}]. Waiting for breakout.",
                 "is_sideways": True,
                 "confidence": 0.0
             })

        # 1. 🛡️ 50% BARRIER LAW
        # If the barrier is violated, we MUST be in defensive mode or looking for shorts
        if "50% BARRIER VIOLATED" in context.sovereign_alert:
             if current_side == "LONG":
                 return await self._format_verdict({"action": "SELL", "reason": "🛡️ SOVEREIGN DECREE: 50% Barrier Violated!", "confidence": 1.0, "is_exit": True})
             
             # If neutral, we can look for a short if trend aligns
             # 🛑 BUT WAIT: If we have a Bullish Structure (HH/HL), we DO NOT Short blindly
             if current_side == "NONE" and trend == "BEARISH":
                 if "BULL" in context.state or "POSSIBLE" in context.state:
                     # We are in a potential reversal, so we don't short the breakdown yet
                     pass
                 else:
                     return await self._format_verdict({"action": "SELL", "reason": "⚔️ Sovereign Short: Barrier Broken + Bearish Trend", "confidence": 0.85})

        # 2. 🛡️ RANGE / CHOP PROTECTION
        # If we are in specific Range states, we DO NOT enter unless it's a breakout
        if "RANGE" in m_state or "CHOP" in m_state:
             # Exception: Breakout Logic (Price > Recent HH for Bull, < Recent LL for Bear)
             # For now, we HOLD and wait for the Structure to resolved to ZigZag
             return await self._format_verdict({
                 "action": "HOLD",
                 "reason": f"🛡️ Sovereign Hold: Market requires clarity. State: {m_state}",
                 "is_sideways": True,
                 "confidence": 0.0
             })

        # 3. ⏳ CHRONO-FATIGUE (The Chord)
        # In V2, we might not have chord_warning, check attribute
        has_chord = getattr(context, 'chord_warning', False)
        
        # 3. 🚀 STRUCTURAL ENTRY (The Grand Secret)
        if current_side == "NONE":
            # Buy on Higher High with GOOD Efficiency (No Warning)
            if m_state == "ZIGZAG_BULL" and not has_chord:
                  # Check for Volume
                 if has_vol_spike:
                     return await self._format_verdict({
                         "action": "BUY",
                         "reason": f"Sovereign Entry: Clean HH + Volume. Price: {current_price}",
                         "confidence": 0.90
                     })
                 elif confidence > 0.7:
                      return await self._format_verdict({
                         "action": "BUY",
                         "reason": f"Sovereign Entry: Structural Strength. Price: {current_price}",
                         "confidence": 0.80
                     })

            # ⛔ PROTECTION: Range Discovery Phase
            if (intent == "Wave 5 Complete" or intent == "Wave C Complete") or is_in_range:
                # If we have a range, use it
                if range_info:
                    if is_in_range:
                        msg = f"Holding: i need Range in SwingMACD point two or there... I discovered range between {range_info['low']:.2f} and {range_info['high']:.2f}"
                        return await self._format_verdict({"action": "HOLD", "reason": msg, "is_sideways": True})
                    
                    # Check for Volume-Confirmed Breakout WITH STATE CONFLUENCE
                    if intent == "Wave C Complete" and current_price > range_info['high'] and has_vol_spike:
                        if "BULL" in m_state or "POSSIBLE_BULL" in m_state:
                             return await self._format_verdict({
                                  "action": "BUY",
                                  "reason": f"Sovereign Breakout BUY: Range broken + State {m_state} + Volume. Price: {current_price}",
                                  "confidence": 0.90
                              })
                    
                    if intent == "Wave 5 Complete" and current_price < range_info['low'] and has_vol_spike:
                          if "BEAR" in m_state or "POSSIBLE_BEAR" in m_state:
                              return await self._format_verdict({
                                  "action": "SELL",
                                  "reason": f"Sovereign Breakout SELL: Range broken + State {m_state} + Volume. Price: {current_price}",
                                  "confidence": 0.90
                              })
                        
                # No range established yet or breakout without volume? HOLD
                reason = f"Holding: {intent}. Establishing Dynamic Range..."
                if range_info:
                    reason = f"Holding: {intent}. Range [{range_info['low']:.2f}-{range_info['high']:.2f}] confirmed. Waiting for 2*Volume spike."
                
                return await self._format_verdict({"action": "HOLD", "reason": reason, "is_sideways": True})

        # --- EXIT LOGIC ---
        if current_side == "LONG":
            if intent == "Wave 5 Complete":
                return await self._format_verdict(details={"action": "SELL", "reason": "Exit LONG: Wave 5 Range Entry", "is_exit": True, "confidence": 1.0, "is_sideways": True})
        elif current_side == "SHORT":
            if intent == "Wave C Complete":
                return await self._format_verdict(details={"action": "BUY", "reason": "Exit SHORT: Wave C Range Entry", "is_exit": True, "confidence": 1.0, "is_sideways": True})

        return await self._format_verdict(details={"action": "HOLD", "reason": "Scanning for Elite Breakout...", "is_sideways": sideways_market})

    # --- 🛠️ V3 UTILITIES ---

    def _get_dynamic_range(self, swings: List[Any]) -> Optional[Dict]:
        """Discovery logic: takes last 3-4 swing points to find a price floor/ceiling."""
        if len(swings) < 3: return None
        
        last_swings = swings[-4:] # Look at last 4 swings
        highs = [s.price for s in last_swings if s.swing_type == "High Swing"]
        lows = [s.price for s in last_swings if s.swing_type == "Low Swing"]
        
        if not highs or not lows: return None
        
        return {
            "high": max(highs),
            "low": min(lows),
            "points": len(last_swings)
        }

    def _check_volume_climax(self, df: pd.DataFrame) -> bool:
        """Detect volume spikes (2x average)"""
        if 'volume' not in df.columns or len(df) < 20: return False
        avg_vol = df['volume'].rolling(20).mean().iloc[-1]
        return bool(df['volume'].iloc[-1] > (avg_vol * 2.0))

    def _is_sideways_v3(self, df: pd.DataFrame) -> bool:
        if len(df) < 20: return False
        recent = df['close'].tail(20)
        price_range = recent.max() - recent.min()
        avg_price = recent.mean()
        range_pct = (price_range / avg_price) * 100 if avg_price > 0 else 0
        return range_pct < 1.0 # Stricter V3 threshold

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'is_exit': details.get('is_exit', False),
            'is_sideways': details.get('is_sideways', False),
            'bypass_trend_filter': details.get('bypass_trend_filter', False)
        }
        return await self.can_i_vote(raw, symbol)
