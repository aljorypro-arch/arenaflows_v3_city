# ==============================================================================
# 🏛️ SOVEREIGN CORE LAW: SWINGMACD V10
# ------------------------------------------------------------------------------
# THIS FILE IS DESIGNATED AS A "HIDDEN SOLDIER" (CORE FOUNDATION).
# ANY MODIFICATION REQUIRES EXPLICIT ROYAL DECREE. 
# PROTECTING THE LOGIC OF MONETARY CYCLES AND MOMENTUM SWINGS.
# ==============================================================================
import pandas_ta as ta
import pandas as pd
import numpy as np

class SwingMACD_v10:
    """
    🌊 SwingMACD v10 (The Royal Indicator)
    
    Logic:
    1. Calculate Standard MACD (12, 26, 9).
    2. Color Histogram based on Momentum (Slope).
    3. DETECT SWINGS (The King's Logic):
       - GREEN Histogram Zone (hist > 0): Find the candle with the HIGHEST HIGH in this zone. -> Mark as "High Swing".
       - RED Histogram Zone (hist < 0): Find the candle with the LOWEST LOW in this zone. -> Mark as "Low Swing".
    4. Provide Hist Value at Swing for divergence analysis.
    """
    
    def __init__(self, fast=12, slow=26, signal=9):
        self.fast = fast
        self.slow = slow
        self.signal = signal

    def calculate(self, df):
        if df.empty:
            return []

        # 1. Calc MACD
        # Explicitly handle columns
        macd_df = ta.macd(df['close'], fast=self.fast, slow=self.slow, signal=self.signal)
        
        if macd_df is None or macd_df.empty:
            return []
            
        col_macd = macd_df.columns[0] # MACD Line
        col_hist = macd_df.columns[1] # Histogram
        col_sig  = macd_df.columns[2] # Signal Line
        
        # Merge to main df for easier iteration
        df = df.copy()
        df['macd'] = macd_df[col_macd]
        df['hist'] = macd_df[col_hist]
        df['signal'] = macd_df[col_sig]
        
        results = []
        prev_hist = 0
        
        # 2. Build Basic Results & Coloring
        for i, row in df.iterrows():
            m = row['macd']
            h = row['hist']
            s = row['signal']
            
            if pd.isna(m): m = 0
            if pd.isna(h): h = 0
            if pd.isna(s): s = 0
            
            # Logic for coloring
            color = "#2962FF"
            if h >= 0:
                color = "#26a69a" if h >= prev_hist else "#b2dfdb"
            else:
                color = "#ef5350" if h <= prev_hist else "#ffcdd2"
            
            prev_hist = h
            
            results.append({
                "time": row['time'],
                "macd": m,
                "signal": s,
                "histogram": h,
                "color": color,
                "swing_type": None,
                "price_at_swing": None,
                "hist_at_swing": None
            })

        # 3. Detect Swings (Zones)
        def process_zone(zone_indices, is_positive):
            if not zone_indices:
                return
            
            extreme_idx = -1
            extreme_val = -float('inf') if is_positive else float('inf')
            
            for idx in zone_indices:
                row = df.iloc[idx]
                if is_positive:
                    if row['high'] > extreme_val:
                        extreme_val = row['high']
                        extreme_idx = idx
                else:
                    if row['low'] < extreme_val:
                        extreme_val = row['low']
                        extreme_idx = idx
            
            if extreme_idx != -1:
                results[extreme_idx]['swing_type'] = "High Swing" if is_positive else "Low Swing"
                results[extreme_idx]['price_at_swing'] = extreme_val
                results[extreme_idx]['hist_at_swing'] = results[extreme_idx]['histogram']

        current_zone_indices = []
        is_positive_zone = None
        
        for i, item in enumerate(results):
            h = item['histogram']
            is_pos = (h >= 0)
            
            if is_positive_zone is None:
                is_positive_zone = is_pos
                current_zone_indices.append(i)
            else:
                if is_pos == is_positive_zone:
                    current_zone_indices.append(i)
                else:
                    process_zone(current_zone_indices, is_positive_zone)
                    is_positive_zone = is_pos
                    current_zone_indices = [i]
        
        if current_zone_indices:
            process_zone(current_zone_indices, is_positive_zone)

        return results
