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

        # --- ⚔️ V3 ACTION LOGIC ---
        
        if current_side == "NONE":
            # ⛔ PROTECTION: Range Discovery Phase
            if (intent == "Wave 5 Complete" or intent == "Wave C Complete") or is_in_range:
                # If we have a range, use it
                if range_info:
                    if is_in_range:
                        msg = f"Holding: i need Range in SwingMACD point two or there... I discovered range between {range_info['low']:.2f} and {range_info['high']:.2f}"
                        return await self._format_verdict({"action": "HOLD", "reason": msg, "is_sideways": True})
                    
                    # Check for Volume-Confirmed Breakout
                    if intent == "Wave C Complete" and current_price > range_info['high'] and has_vol_spike:
                        return await self._format_verdict({
                            "action": "BUY",
                            "reason": f"Sovereign Breakout BUY: Range {range_info['low']:.2f}-{range_info['high']:.2f} broken with Volume (2*X). Price: {current_price}",
                            "confidence": 0.90
                        })
                    
                    if intent == "Wave 5 Complete" and current_price < range_info['low'] and has_vol_spike:
                        return await self._format_verdict({
                            "action": "SELL",
                            "reason": f"Sovereign Breakout SELL: Range {range_info['low']:.2f}-{range_info['high']:.2f} broken with Volume (2*X). Price: {current_price}",
                            "confidence": 0.90
                        })
                        
                # No range established yet or breakout without volume? HOLD
                reason = f"Holding: {intent}. Establishing Dynamic Range..."
                if range_info:
                    reason = f"Holding: {intent}. Range [{range_info['low']:.2f}-{range_info['high']:.2f}] confirmed. Waiting for 2*Volume spike."
                
                return await self._format_verdict({"action": "HOLD", "reason": reason, "is_sideways": True})

            # B. Wave 3 Nitro: Aggressive continuation (Standard V2 behavior)
            if "Developing" in intent and trend == "BULLISH" and confidence > 0.60:
                return await self._format_verdict({
                    "action": "BUY",
                    "reason": f"Nitro Continuation: {intent}",
                    "confidence": max(confidence, 0.75)
                })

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
