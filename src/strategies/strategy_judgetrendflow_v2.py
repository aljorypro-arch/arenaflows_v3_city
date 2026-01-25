import asyncio
import pandas as pd
import numpy as np
from src.core.agent import BaseAgent
import logging

class Strategy_JudgeTrendFlow_v2(BaseAgent):
    """
    JudgeTrendFlow V2 (The Aggressive Sovereign).
    
    Evolution V2:
    - **Color Tolerance**: Accepts 'Neutral/Gray' signals for entry if Price Breakout is verified. 
      (V1 required strict Green/Red). V2 only blocks if color is strictly OPPOSITE.
    - **Fractal Sensitivity**: (Unchanged) Still uses 5-candle fractal for structure.
    - **Exit**: Same Flow Exit.
    """
    
    async def setup(self):
        self.vars = {
            "symbol": "BTCUSDT",
            "timeframe": "5m", 
            "status": "Scanning",  
            "signal_box": None,    
            "wait_candles": 0
        }
        self.required_timeframes = ['5m']
        self.logger.info(f'[JudgeTrendFlow_v2] The Sovereign Executioner (Aggressive Mode) is awake.')

    async def get_verdict(self, symbol=None):
        if not symbol: symbol = self.vars["symbol"]
        
        df = self.get_df() 
        if len(df) < 200: return self._format_verdict("WAIT", 0, "Initializing Data")
        
        df = self._calculate_indicators(df)
        
        current = df.iloc[-1]
        
        # 3. Current State Machine
        state = self.vars["status"]
        my_pos = await self.market.get_position(symbol)
        
        action = "WAIT"
        confidence = 0.0
        motive = f"State: {state}"
        
        # --- STATE: IN TRADE ---
        if my_pos and my_pos.size != 0:
            self.vars["status"] = "InTrade"
            is_long = (my_pos.size > 0)
            hist_color = current['hist_color']
            
            green_shades = ['#26a69a', '#B2DFDB']
            red_shades = ['#ef5350', '#FFCDD2']
            
            # V2 Exit: Still strict on Exit. We don't want to hold losers.
            if is_long:
                 if hist_color in red_shades: # Strictly Red -> Exit
                     action = "EXIT"
                     confidence = 1.0
                     motive = "Flow Exit: Momentum Flip (Red)"
            else:
                 if hist_color in green_shades: # Strictly Green -> Exit
                     action = "EXIT"
                     confidence = 1.0
                     motive = "Flow Exit: Momentum Flip (Green)"
                     
            if action == "WAIT":
                motive = f"Flow Riding: Momentum Clean ({hist_color})"
                
            return self._format_verdict(action, confidence, motive)

        # --- STATE: WAITING FOR BREAKOUT ---
        if state == "WaitingForBreakout":
            box = self.vars["signal_box"]
            self.vars["wait_candles"] += 1
            
            if self.vars["wait_candles"] > 12:
                self.vars["status"] = "Scanning"
                self.vars["signal_box"] = None
                return self._format_verdict("WAIT", 0, "Signal Timeout (Box Expired)")
            
            trigger = box['trigger']
            stop = box['stop']
            direction = box['direction']
            
            c_color = current['hist_color']
            
            # V2 Logic: Relaxed Entry
            # We BLOCK entry only if color is Strictly Opposite.
            # We ALLOW entry if color is Matching OR Neutral (Gray).
            
            green_shades = ['#26a69a', '#B2DFDB']
            red_shades = ['#ef5350', '#FFCDD2']
            
            can_enter = False
            
            if direction == "Long":
                # Entry Condition: Break High AND Not Red
                if current['high'] > trigger:
                     if c_color not in red_shades: # V2 CHANGE: Allow Green OR Gray
                         if current['low'] >= stop: 
                             can_enter = True
            else:
                # Entry Condition: Break Low AND Not Green
                if current['low'] < trigger:
                    if c_color not in green_shades: # V2 CHANGE: Allow Red OR Gray
                        if current['high'] <= stop:
                            can_enter = True
            
            if can_enter:
                action = "BUY" if direction == "Long" else "SELL"
                confidence = 0.95 
                motive = f"Sovereign V2 Entry: Box Breakout Verified ({action})"
                self.vars["status"] = "InTrade" 
                self.vars["signal_box"] = None
            else:
                motive = f"Pending Breakout V2: {self.vars['wait_candles']}/12"
                
            return self._format_verdict(action, confidence, motive)

        # --- STATE: SCANNING ---
        # Same Logic as V1: Detect Swing Box
        is_swing_high = (df['high'].iloc[-3] > df['high'].iloc[-4]) and \
                        (df['high'].iloc[-3] > df['high'].iloc[-5]) and \
                        (df['high'].iloc[-3] > df['high'].iloc[-2]) and \
                        (df['high'].iloc[-3] > current['high'])
                        
        is_swing_low = (df['low'].iloc[-3] < df['low'].iloc[-4]) and \
                       (df['low'].iloc[-3] < df['low'].iloc[-5]) and \
                       (df['low'].iloc[-3] < df['low'].iloc[-2]) and \
                       (df['low'].iloc[-3] < current['low'])

        if is_swing_high:
            sig_candle = df.iloc[-3]
            self.vars["signal_box"] = {
                "direction": "Short",
                "trigger": sig_candle['low'],
                "stop": sig_candle['high']
            }
            self.vars["status"] = "WaitingForBreakout"
            self.vars["wait_candles"] = 2 
            motive = "Signal V2: Swing High. Short Protocol."
            
        elif is_swing_low:
            sig_candle = df.iloc[-3]
            self.vars["signal_box"] = {
                "direction": "Long",
                "trigger": sig_candle['high'],
                "stop": sig_candle['low']
            }
            self.vars["status"] = "WaitingForBreakout"
            self.vars["wait_candles"] = 2
            motive = "Signal V2: Swing Low. Long Protocol."
            
        return self._format_verdict(action, confidence, motive)

    def _calculate_indicators(self, df):
        # Use Authority: SwingMACD_v10 (Same as V1)
        try:
            import sys
            import os
            lab_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../lab"))
            if lab_path not in sys.path: sys.path.append(lab_path)
            
            from SwingMACD_v10 import SwingMACD_v10
            
            # FIX: SwingMACD expects 'time' column
            if 'time' not in df.columns and 'timestamp' in df.columns:
                df['time'] = df['timestamp']

            sm = SwingMACD_v10()
            results = sm.calculate(df)
            
            df['macd'] = [r['macd'] for r in results]
            df['signal'] = [r['signal'] for r in results]
            df['histogram'] = [r['histogram'] for r in results]
            df['hist_color'] = [r['color'] for r in results]
            return df
            
        except ImportError:
            self.logger.error("SwingMACD_v10 not found! Using fallback.")
            return self._calculate_indicators_fallback(df)

    def _calculate_indicators_fallback(self, df):
        close = df['close']
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        signal = macd.ewm(span=9, adjust=False).mean()
        hist = macd - signal
        
        df['macd'] = macd
        df['signal'] = signal
        df['histogram'] = hist
        
        prev_hist = hist.shift(1)
        conditions = [
            (hist >= 0) & (hist >= prev_hist),
            (hist >= 0) & (hist < prev_hist),
            (hist < 0) & (hist <= prev_hist),
            (hist < 0) & (hist > prev_hist)
        ]
        choices = ['#26a69a', '#B2DFDB', '#ef5350', '#FFCDD2']
        df['hist_color'] = np.select(conditions, choices, default='#888888')
        return df

    def _format_verdict(self, action, confidence, basis):
        return {
            'direction': action,
            'confidence': confidence * 100,
            'comment': basis
        }
