
import asyncio
import pandas as pd
import numpy as np
import os
import csv
from datetime import datetime
from src.core.agent import BaseAgent
import logging

class Strategy_JudgeMomentumPulse_OutAllData(BaseAgent):
    """
    JudgeMomentumPulse DEBUGGER.
    Exports every decision step to CSV.
    """
    
    async def setup(self):
        self.vars = {
            "symbol": "BTCUSDT",
            "status": "Scanning"
        }
        self.required_timeframes = ['5m']
        self.logger.info(f'[JudgeDebug] Recording Black Box Data...')
        
        # Setup Debug File
        self.debug_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../lab/outputdata"))
        if not os.path.exists(self.debug_dir): os.makedirs(self.debug_dir)
        
        self.csv_path = os.path.join(self.debug_dir, f"momentum_debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        
        # Write Header
        with open(self.csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                "Timestamp", "Close", "Open", "Vol", "VolMA", "VolRatio", 
                "BodySize", "ATR", "ATRRatio", 
                "CandleColor", "HistColor", "MACD_Match", 
                "VolCond", "AtrCond", "Verdict", "Motive"
            ])

    async def get_verdict(self, symbol=None):
        try:
            if not symbol: symbol = self.vars["symbol"]
            
            # Debug: Check Dataframe Size
            df = self.get_df() 
            df_len = len(df)
            
            # Prepare row data defaults
            vol, vol_ma, vol_ratio = 0, 0, 0
            body_size, atr, atr_ratio = 0, 0, 0
            is_green, hist_color, macd_match = False, "None", False
            cond_vol, cond_atr = False, False
            action, motive = "WAIT", f"Initializing ({df_len}/100)"

            # If enough data, calculate
            if df_len >= 100:
                df = self._calculate_indicators(df)
                current = df.iloc[-1]
                
                vol_ma = current['vol_ma']
                vol = current['volume']
                vol_ratio = vol / vol_ma if vol_ma > 0 else 0
                
                atr = current['atr']
                body_size = abs(current['close'] - current['open'])
                atr_ratio = body_size / atr if atr > 0 else 0
                
                is_green = current['close'] > current['open']
                hist_color = current['hist_color']
                
                macd_green = hist_color in ['#26a69a', '#B2DFDB']
                macd_red = hist_color in ['#ef5350', '#FFCDD2']
                
                macd_match = (is_green and macd_green) or (not is_green and macd_red)
                
                cond_vol = vol_ratio > 1.1
                cond_atr = atr_ratio > 1.2
                
                motive = "Scanning"
                if cond_vol and cond_atr:
                    if macd_match:
                        action = "BUY" if is_green else "SELL"
                        motive = f"TRIGGER: V={vol_ratio:.1f}x A={atr_ratio:.1f}x"
                    else:
                        motive = f"REJECT: MACD ({hist_color})"
                else:
                    if cond_vol: motive = f"REJECT: ATR ({atr_ratio:.1f}x)"
                    elif cond_atr: motive = f"REJECT: Vol ({vol_ratio:.1f}x)"

            # LOG TO CSV (ALWAYS)
            with open(self.csv_path, 'a', newline='') as f:
                writer = csv.writer(f)
                # Timestamp might be missing during init
                ts = df['timestamp'].iloc[-1] if df_len > 0 else "N/A"
                close = df['close'].iloc[-1] if df_len > 0 else 0
                
                writer.writerow([
                    ts, close, 0, 
                    f"{vol:.0f}", f"{vol_ma:.0f}", f"{vol_ratio:.2f}",
                    f"{body_size:.2f}", f"{atr:.2f}", f"{atr_ratio:.2f}",
                    "Green" if is_green else "Red", hist_color, macd_match,
                    cond_vol, cond_atr, action, motive
                ])
                
            return self._format_verdict(action, 0.95 if action != "WAIT" else 0, motive)
            
        except Exception as e:
            self.logger.error(f"CRITICAL DEBUG ERROR: {e}")
            return self._format_verdict("WAIT", 0, f"Error: {e}")

    def _calculate_indicators(self, df):
        # 1. SwingMACD (Authority)
        try:
            import sys
            import os
            lab_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../lab"))
            if lab_path not in sys.path: sys.path.append(lab_path)
            from SwingMACD_v10 import SwingMACD_v10
            
            # FIX: Mapping
            if 'time' not in df.columns and 'timestamp' in df.columns:
                df['time'] = df['timestamp']
            
            sm = SwingMACD_v10()
            results = sm.calculate(df)
            df['hist_color'] = [r['color'] for r in results]
            
        except ImportError:
            df['hist_color'] = '#888888' 

        # 2. Vol MA
        df['vol_ma'] = df['volume'].rolling(window=20).mean()
        
        # 3. ATR (Standard 14)
        # Note: We use shift(1) for High/Low/Close relative ranges, but rolling mean includes current.
        # Ideally to verify "Explosion" we should compare current body to PREVIOUS ATR.
        
        high_low = df['high'] - df['low']
        high_close = (df['high'] - df['close'].shift()).abs()
        low_close = (df['low'] - df['close'].shift()).abs()
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        
        # IMPORTANT: To compare "Current Candle" vs "Background Noise", 
        # we should use the ATR of the PREVIOUS candles.
        # If we include current candle in ATR, a huge candle raises the ATR, making itself look smaller relatively.
        # But for now, sticking to standard rolling for consistency with V1 code, 
        # but let's shift the RESULT of rolling to use [i-1]'s ATR for [i]'s check?
        # Standard indicators usually use current.
        # Let's stick to simple rolling for now to debug the V1 logic exactly.
        
        df['atr'] = true_range.rolling(window=14).mean()
        
        return df

    def _format_verdict(self, action, confidence, basis):
        return {
            'direction': action,
            'confidence': confidence * 100,
            'comment': basis
        }
