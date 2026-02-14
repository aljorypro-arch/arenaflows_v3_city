import asyncio
import pandas as pd
from typing import Dict, Any, Optional, List
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2, MarketContext

class Strategy_Judge_Sovereign_V2_Fighter(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign V2 Fighter
    The first 'Fighter' class judge utilizing Wave Structure Intelligence.
    Focuses on Reversals (Wave 5, Wave C) and Strong Continuations.
    """
    
    async def setup(self):
        self.vars = {}
        self.debugger = get_debugger()
        # Initialize the V2 Engine with enhanced logic
        self.sovereign = SwingMACD_Sovereign_V2(debug=False)
        self.required_timeframes = ['15m']
        self.logger.info(f'[Sovereign_V2_Fighter] ⚔️ المقاتل السيادي جاهز للميدان.')

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Main decision engine with Elite Filters (Divergence, Volume, Squeeze).
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        
        df = self.get_df()
        if df is None or len(df) < 500:
            return await self._format_verdict({"action": "HOLD", "reason": "Insufficient Data"})

        # 🧠 Wave Intelligence Calculation
        results = self.sovereign.calculate(df, output_format='dataclass', include_waves=True)
        context: MarketContext = results.get('market_context')
        
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Analysis Failed"})

        # --- 🛡️ ELITE FILTERS (The Final Polish) ---
        is_sqz = self._check_squeeze(df)
        has_vol_climax = self._check_volume_climax(df)
        div_type = self._check_divergence(df, results.get('swings', [])) # "BULLISH", "BEARISH", "NONE"
        
        intent = context.market_intent
        trend = context.trend
        confidence = context.confidence
        
        self.logger.info(f"[{symbol}] 🛡️ Filters: SQZ={is_sqz} | Vol={has_vol_climax} | Div={div_type}")

        # --- ⚔️ FIGHTER ACTION MATRIX (Enhanced) ---
        
        if current_side == "NONE":
            # ⛔ PROTECTION: Only avoid entry in VERY tight squeeze
            if is_sqz and not (has_vol_climax or div_type != "NONE"):
                return await self._format_verdict({"action": "HOLD", "reason": "Dead Market Protection"})

            # A. Bottom Hunting: End of Correction C
            # Trigger if (Wave C + Confidence > 0.7) OR (Wave C + Divergence/Volume)
            if intent == "Wave C Complete":
                is_valid_entry = confidence > 0.7 or div_type == "BULLISH" or has_vol_climax
                if is_valid_entry:
                    return await self._format_verdict({
                        "action": "BUY",
                        "reason": f"Bottom Hunt: {intent} (Conf: {confidence:.2f}, Div: {div_type})",
                        "confidence": max(confidence, 0.85)
                    })
            
            # B. Wave 3 Nitro: Aggressive continuation
            if "Developing" in intent and trend == "BULLISH" and confidence > 0.75:
                return await self._format_verdict({
                    "action": "BUY",
                    "reason": f"Nitro Continuation: {intent}",
                    "confidence": confidence
                })

            # C. Top Hunting: End of Impulse 5
            if intent == "Wave 5 Complete":
                is_valid_entry = confidence > 0.75 or div_type == "BEARISH" or has_vol_climax
                if is_valid_entry:
                    return await self._format_verdict({
                        "action": "SELL", # This will close Long if we have it, or attempt short
                        "reason": f"Top Hunt: {intent} (Conf: {confidence:.2f}, Div: {div_type})",
                        "confidence": max(confidence, 0.85)
                    })

        # --- EXIT LOGIC ---
        if current_side == "LONG" and (intent == "Wave 5 Complete" or trend == "BEARISH"):
             return await self._format_verdict({"action": "SELL", "reason": "Wave 5 Exit"})
             
        if current_side == "SHORT" and (intent == "Wave C Complete" or trend == "BULLISH"):
             return await self._format_verdict({"action": "BUY", "reason": "Wave C Exit"})

        return await self._format_verdict({"action": "HOLD", "reason": "Scanning for Elite Signals..."})

    # --- 🛠️ HELPER FILTERS ---

    def _check_squeeze(self, df: pd.DataFrame) -> bool:
        """Detect low volatility squeeze using Bollinger Band Width"""
        if len(df) < 20: return False
        basis = df['close'].rolling(20).mean()
        dev = df['close'].rolling(20).std() * 2
        bbw = (dev * 2) / basis
        return bool(bbw.iloc[-1] < bbw.rolling(100).quantile(0.2).iloc[-1])

    def _check_volume_climax(self, df: pd.DataFrame) -> bool:
        """Detect volume spikes (2x average)"""
        if 'volume' not in df.columns or len(df) < 20: return False
        avg_vol = df['volume'].rolling(20).mean()
        return df['volume'].iloc[-1] > avg_vol.iloc[-1] * 2

    def _check_divergence(self, df: pd.DataFrame, swings: List[Any]) -> str:
        """Simple Price-MACD Divergence detection"""
        if len(swings) < 2: return "NONE"
        s1, s2 = swings[-2], swings[-1]
        
        # Bullish Divergence: Lower Low in Price, Higher Low in MACD Histogram
        if s1.swing_type == "Low Swing" and s2.swing_type == "Low Swing":
            if s2.price < s1.price and s2.histogram > s1.histogram:
                return "BULLISH"
        
        # Bearish Divergence: Higher High in Price, Lower High in MACD Histogram
        if s1.swing_type == "High Swing" and s2.swing_type == "High Swing":
            if s2.price > s1.price and s2.histogram < s1.histogram:
                return "BEARISH"
                
        return "NONE"

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        """Sovereign Standard Response Formatter"""
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'bypass_trend_filter': details.get('bypass_trend_filter', False)
        }
        return await self.can_i_vote(raw, symbol)
