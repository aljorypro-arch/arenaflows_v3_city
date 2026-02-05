import pandas as pd
import numpy as np

class SovereignPriceAction:
    """
    ⚔️ Sovereign Price Action Skill
    -------------------------------
    The art of reading the naked chart. 
    Specializes in finding 'Swings' and detecting Market Structure Shifts (MSS).
    Migrated from the elite SovereignCourtCity system.
    """

    @staticmethod
    def get_last_swing_low(df: pd.DataFrame, current_index: int, lookback: int = 50) -> float:
        """Finds the most recent valid 'V-Shape' Swing Low."""
        start = max(0, current_index - lookback)
        window = df.iloc[start:current_index]
        
        # Search backwards for a confirmed swing low
        for i in range(len(window) - 2, 1, -1):
            curr_low = window.iloc[i]['low']
            prev_low = window.iloc[i-1]['low']
            next_low = window.iloc[i+1]['low']
            prev2_low = window.iloc[i-2]['low'] if i >= 2 else float('inf')
            
            # Confirmed V-Shape (Higher lows on both sides)
            if curr_low < prev_low and curr_low < next_low and curr_low < prev2_low:
                return curr_low
        
        return window['low'].min() # Fallback

    @staticmethod
    def get_last_swing_high(df: pd.DataFrame, current_index: int, lookback: int = 50) -> float:
        """Finds the most recent valid 'Inverted V-Shape' Swing High."""
        start = max(0, current_index - lookback)
        window = df.iloc[start:current_index]
        
        for i in range(len(window) - 2, 1, -1):
            curr_high = window.iloc[i]['high']
            prev_high = window.iloc[i-1]['high']
            next_high = window.iloc[i+1]['high']
            prev2_high = window.iloc[i-2]['high'] if i >= 2 else float('-inf')

            if curr_high > prev_high and curr_high > next_high and curr_high > prev2_high:
                return curr_high
                
        return window['high'].max()

    @staticmethod
    def detect_mss(current_close: float, last_swing: float, direction: str) -> bool:
        """
        Detects Market Structure Shift (MSS).
        Returns True if the structure is BROKEN.
        """
        if direction == "LONG":
            # Structure is Bullish (Higher Lows). Broken if Close < Last Swing Low.
            return current_close < last_swing
        elif direction == "SHORT":
            # Structure is Bearish (Lower Highs). Broken if Close > Last Swing High.
            return current_close > last_swing
        return False
