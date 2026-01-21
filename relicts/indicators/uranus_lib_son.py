import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Literal
from dataclasses import dataclass
from enum import Enum
import pandas_ta as ta

# --- Data Structures for the Son of Uranus ---

class Trend(Enum):
    UP = "UP"
    DOWN = "DOWN"
    NEUTRAL = "NEUTRAL"

@dataclass
class MarketStructureEvent:
    index: int
    timestamp: pd.Timestamp
    type: Literal["BOS", "MSS", "SWEEP", "H_SWING_BREAK"]
    direction: Literal["UP", "DOWN"]
    level: float
    description: str

class UranusLibrarySon:
    """
    🏹 UranusLibrarySon (The Sniper Son)
    
    A specialized logic engine that combines Uranus SMC rules with SwingMACD intelligence.
    Focused on:
    1. Detecting H_swing/L_swing based on MACD Histogram zones.
    2. Monitoring MSS (Market Structure Shift) for Flip/Exit logic.
    """

    def __init__(self, fast=12, slow=26, signal=9):
        self.fast = fast
        self.slow = slow
        self.signal = signal
        self.trend: Trend = Trend.NEUTRAL
        self.last_h_swing: Optional[float] = None
        self.last_l_swing: Optional[float] = None
        self.events: List[MarketStructureEvent] = []

    def process_data(self, df: pd.DataFrame) -> List[MarketStructureEvent]:
        """
        Processes a dataframe and identifies SwingMACD H_swings and MSS.
        """
        if len(df) < 30: return []
        
        df = df.copy()
        new_events = []
        
        # 1. Calculate SwingMACD Components
        macd_df = ta.macd(df['close'], fast=self.fast, slow=self.slow, signal=self.signal)
        if macd_df is None or macd_df.empty: return []
        
        df['hist'] = macd_df.iloc[:, 1] # Histogram
        
        # 2. Detect Swings (H_swing / L_swing)
        # We look for the extreme in the current/last Histogram zone
        self._detect_swings_logic(df)
        
        # 3. Check for H_swing Break (The "Monster" Trigger)
        current_close = df['close'].iloc[-1]
        if self.last_h_swing and current_close > self.last_h_swing:
            evt = MarketStructureEvent(
                index=len(df)-1,
                timestamp=df.index[-1],
                type="H_SWING_BREAK",
                direction="UP",
                level=self.last_h_swing,
                description=f"🚀 Monster Trigger: H_swing {self.last_h_swing} broken upward."
            )
            new_events.append(evt)
            # Clear it to avoid double trigger
            self.last_h_swing = None 

        return new_events

    def _detect_swings_logic(self, df: pd.DataFrame):
        """
        Internal logic to find H_swing and L_swing based on MACD Hist.
        Mirroring SwingMACD_v10 logic.
        """
        # Scan recent candles in the same histogram zone
        hist = df['hist']
        if len(hist) < 2: return
        
        current_pos = hist.iloc[-1] >= 0
        
        # Find zone start
        zone_start = 0
        for i in range(len(hist)-2, -1, -1):
            if (hist.iloc[i] >= 0) != current_pos:
                zone_start = i + 1
                break
        
        zone_df = df.iloc[zone_start:]
        if current_pos:
            # Positive zone -> Find H_swing
            self.last_h_swing = zone_df['high'].max()
        else:
            # Negative zone -> Find L_swing
            self.last_l_swing = zone_df['low'].min()

    def check_mss(self, df: pd.DataFrame, side: str) -> bool:
        """
        Checks for MSS (Market Structure Shift) on 15m/5m.
        Used by the Secretary to Flip or Exit.
        """
        if len(df) < 5: return False
        
        # Simple MSS Logic for the Son:
        # If side is BUY (looking for flip to SELL), we need current candle to close below previous swing low.
        # This is the "Practical App" from Page 4.
        
        current_close = df['close'].iloc[-1]
        prev_low = df['low'].iloc[-5:-1].min()
        
        if side == "BUY" and current_close < prev_low:
            return True # Bearish MSS
        
        prev_high = df['high'].iloc[-5:-1].max()
        if side == "SELL" and current_close > prev_high:
            return True # Bullish MSS
            
        return False
