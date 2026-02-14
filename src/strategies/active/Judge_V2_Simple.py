
import asyncio
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2

class Strategy_Judge_V2_Simple(BaseAgent):
    """
    ⚖️ Judge V2 Simple - The "No Nonsense" Strategy
    
    Logic:
    - Engine: SwingMACD_Sovereign_V2 (Enhanced Intelligence)
    - Entry: TREND=Bullish + WAVE=Impulse + CONFIDENCE>65%
    - Exit: WAVE=Correction OR TREND=Bearish
    """
    
    async def setup(self):
        """Initialize the V2 Engine"""
        self.vars = {}
        # ⚡ Initialize the new V2 engine
        self.sovereign = SwingMACD_Sovereign_V2(
            swing_sensitivity=0.15,
            min_swing_size=0.5,
            debug=False
        )
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge_V2_Simple] Ready for trial (Engine: SwingMACD V2).')

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """
        Simple Verdict Logic
        """
        position = my_pos or kwargs.get('position', {})
        
        # 1. Get Data & Calculate
        df = self.get_df()
        if df is None or df.empty:
            return await self._format_verdict({"action": "HOLD", "reason": "No Data"})
            
        # ⚡ Use V2 Engine with Dataclass output for easy access
        results = self.sovereign.calculate(df, output_format='dataclass', include_waves=True)
        
        # 2. Extract Intelligence
        context = results.get('market_context')
        if not context:
            return await self._format_verdict({"action": "HOLD", "reason": "Initializing..."})
            
        # Current Candle Data
        current_candle = results['candles'][-1]
        histogram = current_candle['histogram']
        
        # 3. Analyze State
        is_bullish = context.trend == "BULLISH"
        is_impulse = context.wave == "IMPULSE" or (histogram > 0 and histogram > results['candles'][-2]['histogram'])
        confidence = context.confidence * 100 # Convert to percentage
        
        # 📝 Log Status (For Debugging)
        self.logger.info(
            f"[{symbol}] Trend:{context.trend} | Wave:{context.wave} | Conf:{confidence:.0f}%"
        )

        # 4. Decision Logic
        
        # --- ENTRY LOGIC (BUY) ---
        if position.get('side') == "NONE":
            # ⚡ Simple Entry: Bullish Trend + (Impulse OR Reliable Complex) + Confidence >= 45%
            if is_bullish and (is_impulse or context.wave == "COMPLEX") and confidence >= 45:
                # Extra check: Histogram must be positive for long
                if histogram > 0:
                    return await self._format_verdict({
                        "action": "BUY", 
                        "reason": f"V2 Bullish Setup (Conf: {confidence:.0f}%)",
                        "confidence": context.confidence
                    })
        
        # --- EXIT LOGIC (SELL) ---
        elif position.get('side') == "LONG":
            # Simple Exit: Trend Change or Deep Correction
            if context.trend == "BEARISH":
                return await self._format_verdict({
                    "action": "SELL", 
                    "reason": "Trend Reversal (Bearish V2)",
                    "confidence": 0.9
                })
            
            # Early Exit: Confidence drops significantly below entry
            if confidence < 40:
                 return await self._format_verdict({
                    "action": "SELL", 
                    "reason": "Confidence Lost (Secure Profit)",
                    "confidence": 0.8
                })


        return await self._format_verdict({"action": "HOLD", "reason": "Waiting for Setup"})

    async def _format_verdict(self, details, symbol=None):
        """Helper to normalize verdict and apply sovereignty filter"""
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'bypass_trend_filter': details.get('bypass_trend_filter', False)
        }
        verdict = await self.can_i_vote(raw, symbol)
        
        if raw['direction'] != verdict['direction']:
             self.logger.warning(f"[{symbol}] ⚖️ Sovereign Filter Overrode Verdict: {raw['direction']} -> {verdict['direction']} | Reason: {verdict.get('comment')}")
             
        return verdict
