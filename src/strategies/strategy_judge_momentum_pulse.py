import asyncio
import pandas as pd
import numpy as np
from src.core.agent import BaseAgent
import logging

class Strategy_JudgeMomentumPulse(BaseAgent):
    """
    JudgeMomentumPulse (The Sovereign Sprinter).
    
    Philosophy: "He who hesitates is lost."
    Unlike the Structural Judge who waits for a fortress (Box) to break,
    this Judge waits for an Explosion (Pulse) and jumps on the debris.
    """
    
    async def setup(self):
        self.vars = {
            "symbol": "BTCUSDT",
            "status": "Scanning"
        }
        self.required_timeframes = ['5m']
        self.logger.info(f'[JudgeMomentumPulse] The Sovereign Sprinter is warming up.')

    async def get_verdict(self, symbol=None):
        if not symbol: symbol = self.vars["symbol"]
        
        df = self.get_df() 
        if len(df) < 100: return self._format_verdict("WAIT", 0, "Initializing Data")
        
        # 1. Calculate Indicators (Using SwingMACD Logic + Volatility)
        df = self._calculate_indicators(df)
        
        current = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 2. Position Management
        my_pos = await self.market.get_position(symbol)
        
        action = "WAIT"
        confidence = 0.0
        motive = "Scanning for Pulse..."
        
        # --- STATE: IN TRADE (Tight Leash) ---
        if my_pos and my_pos.size != 0:
            is_long = (my_pos.size > 0)
            
            # Exit Logic: Momentum Death or Reversal
            # 1. Color Flip (Standard)
            # 2. Candle closes below previous low (Trailing Stop for Parabolic moves)
            
            if is_long:
                # Stop Loss Trail
                if current['close'] < prev['low']:
                    action = "EXIT"
                    confidence = 1.0
                    motive = "Pulse Exit: Trailing Stop Hit"
                elif current['hist_color'] in ['#ef5350', '#FFCDD2']: # Red
                    action = "EXIT"
                    confidence = 0.9
                    motive = "Pulse Exit: Momentum Faded"
            else:
                # Short Trail
                if current['close'] > prev['high']:
                    action = "EXIT"
                    confidence = 1.0
                    motive = "Pulse Exit: Trailing Stop Hit"
                elif current['hist_color'] in ['#26a69a', '#B2DFDB']: # Green
                    action = "EXIT"
                    confidence = 0.9
                    motive = "Pulse Exit: Momentum Faded"
            
            if action == "WAIT":
                motive = "Pulse Riding: Chasing the Rocket"
                
            return self._format_verdict(action, confidence, motive)

        # --- STATE: SCANNING (The Pulse Detector) ---
        
        # Condition 1: VOLUME SPIKE (Fuel)
        # Volume must be > 1.1x Average Volume (20) - SENSITIVITY INCREASED
        vol_spike = current['volume'] > (current['vol_ma'] * 1.1)
        
        # Condition 2: EXPLOSIVE MOVE (Ignition)
        # Body size > 1.2x ATR (Volatility Expansion) - SENSITIVITY INCREASED
        body_size = abs(current['close'] - current['open'])
        atr_cond = body_size > (current['atr'] * 1.2)
        
        # Condition 3: MACD ALIGNMENT (Direction)
        # Must match the direction of the candle
        is_green_candle = current['close'] > current['open']
        macd_green = current['hist_color'] in ['#26a69a', '#B2DFDB']
        macd_red = current['hist_color'] in ['#ef5350', '#FFCDD2']
        
        # ENTRY LOGIC
        if vol_spike and atr_cond:
            if is_green_candle and macd_green:
                action = "BUY"
                confidence = 0.95
                motive = "MOMENTUM PULSE: Vol+ATR+MACD Uptrend"
                
            elif not is_green_candle and macd_red:
                # Red Candle + Red MACD
                action = "SELL"
                confidence = 0.95
                motive = "MOMENTUM PULSE: Vol+ATR+MACD Downtrend"
        
        return self._format_verdict(action, confidence, motive)

    def _calculate_indicators(self, df):
        # 1. SwingMACD (Authority)
        try:
            import sys
            import os
            lab_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../lab"))
            if lab_path not in sys.path: sys.path.append(lab_path)
            from SwingMACD_v10 import SwingMACD_v10
            
            # FIX: Mapping timestamp to time for SwingMACD
            if 'time' not in df.columns and 'timestamp' in df.columns:
                df['time'] = df['timestamp']
            
            sm = SwingMACD_v10()
            results = sm.calculate(df)
            
            df['hist_color'] = [r['color'] for r in results]
            
        except ImportError:
            # Fallback (Simulated for safety)
            df['hist_color'] = '#888888' 

        # 2. Volume MA (20)
        df['vol_ma'] = df['volume'].rolling(window=20).mean()
        
        # 3. ATR (14) - Average True Range
        high_low = df['high'] - df['low']
        high_close = (df['high'] - df['close'].shift()).abs()
        low_close = (df['low'] - df['close'].shift()).abs()
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        df['atr'] = true_range.rolling(window=14).mean()
        
        return df

    def _format_verdict(self, action, confidence, basis):
        return {
            'direction': action,
            'confidence': confidence * 100,
            'comment': basis
        }

"""
================================================================================
📜 شرح المنطق (Judge Momentum Pulse) 🇸🇦
================================================================================

هذا القاضي هو "المطارد" (The Runner). فلسفته: "لا تنتظر القطار ليتوقف، اقفز عليه وهو مسرع".

1. مبدأ النبض (The Pulse):
   - لا نهتم بالقمم والقيعان (الهيكل).
   - نهتم فقط بـ "الانفجار اللحظي".
   - نبحث عن شمعة تخبرنا: "الحيتان دخلوا الآن!".

2. شروط الدخول (The ignition):
   - الشرط 1 (الوقود): حجم التداول (Volume) يجب أن يكون أكبر من 1.5 ضعف المتوسط. هذا يضمن وجود سيولة حقيقية تدفع السعر.
   - الشرط 2 (الانفجار): جسم الشمعة يجب أن يكون ضخماً (أكبر من 1.5 ضعف الـ ATR). هذا يعني أن السعر تحرك بقوة غير معتادة.
   - الشرط 3 (الاتجاه): لون الماكد يجب أن يوافق لون الشمعة. لضمان أن الزخم يدعم الحركة.

3. استراتيجية الخروج (The Ejection):
   - هذا النوع من التداول خطير، لذا الخروج صارم جداً.
   - نستخدم "وقف الخسارة المتحرك" (Trailing Stop) بناءً على الشمعة السابقة.
   - إذا ارتفع السعر، نرفع الوقف تحت ذيل الشمعة السابقة فوراً.
   - هذا يسمح بركوب "الصواريخ" (Parabolic Moves) والخروج فوراً عند أول إشارة ضعف.

النتيجة: هذا القاضي سيقتنص الحركات العنيفة التي فوتها القاضي الهيكلي، لكنه قد يتعرض لـ "الإشارات الكاذبة" في الأسواق المتذبذبة.
================================================================================
"""
