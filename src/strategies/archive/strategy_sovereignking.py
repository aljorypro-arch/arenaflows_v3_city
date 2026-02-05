import asyncio
from src.core.agent import BaseAgent
import pandas as pd
import numpy as np

class Strategy_SovereignKing(BaseAgent):
    """
    👑 SovereignKing (The Ruler of Structure)
    
    Philosophy:
    - The King does not care about intraday noise.
    - The King only moves when the Kingdom's borders (Market Structure) are breached.
    - Logic: Daily Market Structure Shift (MSS).
    
    Rules:
    - IDENTIFY Swing Highs/Lows on Daily Chart (3-bar fractal).
    - BEARISH SHIFT (-MSS): Close < Last Major Swing Low.
    - BULLISH SHIFT (+MSS): Close > Last Major Swing High.
    - VETO POWER: If King is Bearish, buying is treason.
    """
    async def setup(self):
        self.vars = {
            "symbol": "BTCUSDT",
            "trend": "NEUTRAL", # BULLISH, BEARISH
            "last_mss_level": 0.0,
            "pivot_lookback": 3 # 3 bars left, 3 bars right (Strong Pivot)
        }
        self.required_timeframes = ['1d'] # The King's View
        self.logger.info(f'[SovereignKing] The King has ascended to the throne.')

    async def get_verdict(self, symbol=None):
        if not symbol: symbol = self.vars["symbol"]
        
        # 1. Fetch Daily Data (The Map)
        # We need enough history to find swings
        candles = await self.market.get_candles(symbol, '1d', limit=100)
        if not candles: return self._format_verdict({"action": "WAIT", "basis": "No Data"})
        
        # Convert to DataFrame manually if needed, or assume get_candles returns list/dict
        # Assuming list of dicts:
        df = pd.DataFrame(candles)
        # Ensure numeric
        for col in ['open', 'high', 'low', 'close']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
        # 2. Identify Swings (The Fortresses)
        swings = self._find_swings(df, self.vars['pivot_lookback'])
        if not swings['highs'] or not swings['lows']:
            return self._format_verdict({"action": "WAIT", "basis": "No Swings Found"})
            
        # 3. Determine Structure (The Law)
        # King's Update: Use LIVE Price against HISTORICAL Pivots
        current_price = df['close'].iloc[-1]
        
        # We only look for pivots in the CLOSED candles (excluding the current forming day)
        # to establish the "Fortress Walls"
        closed_df = df.iloc[:-1] # Exclude today
        swings = self._find_swings(closed_df, self.vars['pivot_lookback'])
        
        if not swings['highs'] or not swings['lows']:
             return self._format_verdict({"action": "WAIT", "basis": "No Historical Swings"})
             
        # Find Last Confirmed Swing Low and Swing High
        last_swing_low = swings['lows'][-1] # (index, price)
        last_swing_high = swings['highs'][-1] # (index, price)
        
        sl_price = last_swing_low[1]
        sh_price = last_swing_high[1]
        
        action = "WAIT"
        confidence = 0.0
        basis = "Holding Throne"
        
        # INTRADAY BREAK LOGIC
        # If today's price breaks the historical wall -> ATTACK
        
        if current_price < sl_price:
            # Structure Broken Down (Intraday)
            action = "SELL"
            confidence = 1.0 # The King strikes immediately
            basis = f"👑 KING DECREE: INTRA-DAY BREAK! Current {current_price} < Support {sl_price}"
            self.vars["trend"] = "BEARISH"
            
        elif current_price > sh_price:
            # Structure Broken Up (Intraday)
            action = "BUY"
            confidence = 1.0
            basis = f"👑 KING DECREE: INTRA-DAY BREAK! Current {current_price} > Resistance {sh_price}"
            self.vars["trend"] = "BULLISH"
            
        else:
            # Within Range. Maintain Regime.
            if self.vars["trend"] == "BEARISH":
                # If we are bearish but price is bouncing?
                # King stays Short unless Resistance is broken
                action = "SELL" 
                basis = f"👑 King's Will: Maintenance Short (Below {sh_price})"
                confidence = 0.8
            elif self.vars["trend"] == "BULLISH":
                action = "BUY"
                basis = f"👑 King's Will: Maintenance Long (Above {sl_price})"
                confidence = 0.8
            else:
                action = "WAIT"
                basis = f"👑 King is Silent (Range: {sl_price} - {sh_price})"

        return self._format_verdict({
            "action": action,
            "confidence": confidence * 100,
            "basis": basis
        })

    def _find_swings(self, df, lookback):
        highs = []
        lows = []
        # Robust Pivot Detection on CLOSED data
        # We need N bars left and N bars right
        # Loop range must respect the lookback and bounds
        if len(df) < lookback * 2 + 1: return {"highs": [], "lows": []}

        for i in range(lookback, len(df) - lookback):
            # Check High
            current_high = df['high'].iloc[i]
            is_high = True
            for k in range(1, lookback + 1):
                if df['high'].iloc[i-k] > current_high or df['high'].iloc[i+k] > current_high:
                    is_high = False
                    break
            if is_high:
                highs.append((i, current_high))
                
            # Check Low
            current_low = df['low'].iloc[i]
            is_low = True
            for k in range(1, lookback + 1):
                if df['low'].iloc[i-k] < current_low or df['low'].iloc[i+k] < current_low:
                    is_low = False
                    break
            if is_low:
                lows.append((i, current_low))
                
        return {"highs": highs, "lows": lows}

    def _format_verdict(self, details):
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }
