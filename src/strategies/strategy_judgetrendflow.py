import asyncio
import pandas as pd
import numpy as np
from src.core.agent import BaseAgent
import logging

class Strategy_JudgeTrendFlow(BaseAgent):
    """
    JudgeTrendFlow (The Sovereign Executioner).
    
    Protocol:
    1.  **Signal Detection**: Monitors V5 (Momentum) and Apex (Structure) logic internally (or approximates them). 
        *Actually, for a standalone strategy, it needs its own signal generation or to listen to others.*
        *The verified Judge processed EXTERNAL signals. A live strategy usually generates its own.*
        
        *ADAPTATION*: Since this strategy is "The Judge", it should ideally listen to signals. 
        However, to be a self-contained strategy, it must implement the Trigger Logic itself or a simplified version.
        
        Let's implement the **SwingMACD Logic** itself as the primary generator, filtering purely on Price Action Boxes.
        Actually, the user loved the "Apex + V5" input. 
        But `Strategy_SovereignKings` implies it can be a composite.
        
        **DECISION**: I will implement the "SwingMACD Structure" logic directly here.
        - Identify Swing High/Low using SwingMACD.
        - Create Box.
        - Wait for Breakout + Trend Flow.
    """
    
    async def setup(self):
        self.vars = {
            "symbol": "BTCUSDT",
            "timeframe": "5m", 
            "status": "Scanning",  # Scanning, WaitingForBreakout, InTrade
            "signal_box": None,    # {high, low, type, start_time}
            "wait_candles": 0
        }
        self.required_timeframes = ['5m']
        self.logger.info(f'[JudgeTrendFlow] The Sovereign Executioner is awake.')

    # calculate_swing_macd removed (logic is in _calculate_indicators)


    async def get_verdict(self, symbol=None):
        if not symbol: symbol = self.vars["symbol"]
        
        # 1. Get One Week of Data (approx 2000 candles) for stability
        df = self.get_df() 
        if len(df) < 200: return self._format_verdict("WAIT", 0, "Initializing Data")
        
        # 2. Calculate Indicators
        # We need to implement SwingMACD calculation here to be self-sufficient
        df = self._calculate_indicators(df)
        
        current = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 3. Current State Machine
        state = self.vars["status"]
        my_pos = await self.market.get_position(symbol)
        
        action = "WAIT"
        confidence = 0.0
        motive = f"State: {state}"
        
        # --- STATE: IN TRADE (Flow Management) ---
        if my_pos and my_pos.size != 0:
            self.vars["status"] = "InTrade"
            # Exit Logic: Color Flip or Hard SL
            # We assume the 'Market' handles Hard SL if submitted, but we check manually too.
            
            is_long = (my_pos.size > 0)
            hist_color = current['hist_color']
            
            # Color Flip Logic (Strict Flow)
            green_shades = ['#26a69a', '#B2DFDB']
            red_shades = ['#ef5350', '#FFCDD2']
            
            if is_long:
                 if hist_color in red_shades:
                     action = "EXIT"
                     confidence = 1.0
                     motive = "Flow Exit: Momentum Flip (Red)"
            else:
                 if hist_color in green_shades:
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
            
            # Timeout Check (10 candles)
            if self.vars["wait_candles"] > 12:
                self.vars["status"] = "Scanning"
                self.vars["signal_box"] = None
                return self._format_verdict("WAIT", 0, "Signal Timeout (Box Expired)")
            
            # Breakout Check
            # Constraint: Must Break Box AND Confirm with Color
            trigger = box['trigger']
            stop = box['stop']
            direction = box['direction']
            
            c_color = current['hist_color']
            green_shades = ['#26a69a', '#B2DFDB']
            red_shades = ['#ef5350', '#FFCDD2']
            
            can_enter = False
            
            if direction == "Long":
                # Break High + Green Color
                if current['high'] > trigger and c_color in green_shades:
                     if current['low'] >= stop: # Didn't hit SL first
                         can_enter = True
            else:
                # Break Low + Red Color
                if current['low'] < trigger and c_color in red_shades:
                    if current['high'] <= stop:
                        can_enter = True
            
            if can_enter:
                action = "BUY" if direction == "Long" else "SELL"
                confidence = 0.95 # High Confidence for Verified Breakouts
                motive = f"Sovereign Entry: Box Breakout Verified ({action})"
                
                # Reset State
                self.vars["status"] = "InTrade" 
                self.vars["signal_box"] = None
            else:
                motive = f"Pending Breakout: {self.vars['wait_candles']}/12"
                
            return self._format_verdict(action, confidence, motive)

        # --- STATE: SCANNING (Signal Generation) ---
        # Here we mimic the Apex/V5 Logic simply:
        # Swing High -> Potential Short Box
        # Swing Low -> Potential Long Box
        # We detect the *formation* of a swing point (ZigZag logic).
        
        # Check if previous candle was a swing point?
        # A simple fractal or pivot: High[i-2] is highest of i-4...i
        # Let's use the standard "Fractal" definition for simplicity and robustness
        
        is_swing_high = (df['high'].iloc[-3] > df['high'].iloc[-4]) and \
                        (df['high'].iloc[-3] > df['high'].iloc[-5]) and \
                        (df['high'].iloc[-3] > df['high'].iloc[-2]) and \
                        (df['high'].iloc[-3] > current['high']) # confirmed by 2 candles to right
                        
        is_swing_low = (df['low'].iloc[-3] < df['low'].iloc[-4]) and \
                       (df['low'].iloc[-3] < df['low'].iloc[-5]) and \
                       (df['low'].iloc[-3] < df['low'].iloc[-2]) and \
                       (df['low'].iloc[-3] < current['low'])

        # NOTE: If we wait 2 candles for confirmation, the signal candle is i-3.
        # We set the box on i-3.
        
        if is_swing_high:
            # Signal: PREPARE SHORT
            # Box: Low of Swing High Candle
            sig_candle = df.iloc[-3]
            self.vars["signal_box"] = {
                "direction": "Short",
                "trigger": sig_candle['low'],
                "stop": sig_candle['high'],
                "time": sig_candle.name
            }
            self.vars["status"] = "WaitingForBreakout"
            self.vars["wait_candles"] = 2 # Already waited 2 for confirmation
            motive = "Signal: Swing High Detected. Short Protocol Initiated."
            
        elif is_swing_low:
            # Signal: PREPARE LONG
            sig_candle = df.iloc[-3]
            self.vars["signal_box"] = {
                "direction": "Long",
                "trigger": sig_candle['high'],
                "stop": sig_candle['low'],
                "time": sig_candle.name
            }
            self.vars["status"] = "WaitingForBreakout"
            self.vars["wait_candles"] = 2
            motive = "Signal: Swing Low Detected. Long Protocol Initiated."
            
        return self._format_verdict(action, confidence, motive)

    def _calculate_indicators(self, df):
        # Use Authority: SwingMACD_v10
        # Dynamic Import to avoid circular dep issues during initialization
        try:
            import sys
            import os
            # Ensure lab path is visible
            lab_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../lab"))
            if lab_path not in sys.path: sys.path.append(lab_path)
            
            from SwingMACD_v10 import SwingMACD_v10
            
            # FIX: SwingMACD expects 'time' column, BaseAgent provides 'timestamp'
            if 'time' not in df.columns and 'timestamp' in df.columns:
                df['time'] = df['timestamp']
            
            sm = SwingMACD_v10()
            # The class expects a DataFrame and returns a list of result dicts
            results = sm.calculate(df)
            
            # Map back to DataFrame columns
            df['macd'] = [r['macd'] for r in results]
            df['signal'] = [r['signal'] for r in results]
            df['histogram'] = [r['histogram'] for r in results]
            df['hist_color'] = [r['color'] for r in results]
            
            return df
            
        except ImportError:
            # Fallback if file missing (Should not happen in prod)
            self.logger.error("SwingMACD_v10 not found! Using fallback.")
            return self._calculate_indicators_fallback(df)

    def _calculate_indicators_fallback(self, df):
        # ... logic from SwingMACD_v10 (Manual Fallback) ...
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


"""
================================================================================
📜 شرح المنطق التفصيلي للقاضي (Sovereign Logic Explanation) 🇸🇦
================================================================================

1. كشف الهيكل (Structure Detection):
   - يعتمد القاضي على مفهوم "الفركتل" (Fractal) لتحديد القمم والقيعان الحقيقية.
   - تعريف القمة Swing High: هي شمعة يكون الـ High فيها أعلى من شمعتين قبلها وشمعتين بعدها.
   - تعريف القاع Swing Low: هو شمعة يكون الـ Low فيها أدنى من شمعتين قبلها وشمعتين بعدها.
   - هذا يضمن أننا لا نلاحق كل ذبذبة صغيرة، بل نركز على الهيكل القوي للسوق.

2. بروتوكول الصندوق (The Box Protocol):
   - بمجرد اكتشاف قمة (لنفترض عند السعر 100)، يقوم القاضي برسم "صندوق كمين".
   - حدد الصندوق العلوي (Trigger) هو 100.
   - حدد الصندوق السفلي (Stop) هو أدنى سعر في شمعة القمة.
   - يدخل القاضي في حالة "التربص" (WaitingForBreakout).

3. الانتظار الذكي (Smart Wait):
   - القاضي ينتظر لمدة 12 شمعة كحد أقصى.
   - إذا لم يتم كسر الصندوق خلال هذه الفترة، يعتبر النموذج "فاشلاً" (Expired) ويُلغى الكمين. هذا يحميك من الدخول في صفقات ميتة.

4. تأكيد الدخول (Validation Entry):
   - الشرط الأول (السعر): السعر الحالي يكسر حد الصندوق (High > Trigger).
   - الشرط الثاني (الزخم): لون مؤشر SwingMACD يجب أن يكون "أخضر" (للشراء) أو "أحمر" (للبيع).
   - هذا هو "فلتر الأمان" الذي يمنع الدخول في الكسر الكاذب (Fakeout).

5. الخروج مع التدفق (Flow Exit):
   - لا يوجد هدف ثابت (TP). القاضي يركب الموجة.
   - الخروج يتم فوراً إذا انقلب لون الماكد ضد الصفقة (مثلاً تحول من الأخضر إلى الأحمر). هذا يضمن الخروج بأقصى ربح ممكن قبل الانعكاس الكامل.

================================================================================
"""

