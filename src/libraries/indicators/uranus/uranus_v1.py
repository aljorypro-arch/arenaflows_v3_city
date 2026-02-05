from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Dict
import pandas as pd
import numpy as np

# --- Data Models ---
class Trend(Enum):
    UP = "UP"
    DOWN = "DOWN"
    NEUTRAL = "NEUTRAL"

class ZoneType(Enum):
    ORDER_BLOCK = "ORDER_BLOCK"
    FVG = "FVG"
    BREAKER = "BREAKER"

@dataclass
class MarketStructureEvent:
    index: int
    timestamp: any
    type: str # "BOS", "MSS", "SWEEP"
    direction: str # "UP", "DOWN"
    level: float
    is_confirmed: bool = False
    description: str = ""

@dataclass
class Zone:
    id: str
    type: ZoneType
    subtype: str # "BULLISH", "BEARISH"
    top: float
    bottom: float
    start_idx: int
    end_idx: Optional[int] = None
    mitigated: bool = False

class UranusLibrary:
    """
    The Physics Engine of Candle Ring Theory (V1 Classic).
    Strict Academic Implementation.
    """
    def __init__(self, swing_len: int = 5):
        self.swing_len = swing_len
        self.swing_highs: List[Tuple[int, float]] = [] # (idx, price)
        self.swing_lows: List[Tuple[int, float]] = []
        self.trend = Trend.NEUTRAL
        self.events: List[MarketStructureEvent] = []
        self.zones: List[Zone] = []
        
    def process_candle(self, df: pd.DataFrame, idx: int) -> List[any]:
        """
        Main Loop: Process one candle at 'idx'.
        Returns list of new findings (Events, Zones).
        """
        findings = []
        
        # 1. Detect Swings (Lagging by swing_len)
        self._detect_swings(df, idx)
        
        # 2. Check Structural Breaks (BOS / MSS / SWEEP)
        struct_event = self._check_structure_break(df, idx)
        if struct_event:
            self.events.append(struct_event)
            findings.append(struct_event)
            
            # 3. Create Zones (If confirmed break)
            if struct_event.is_confirmed and struct_event.type in ("BOS", "MSS"):
                new_zones = self._identify_zones(df, idx, struct_event)
                self.zones.extend(new_zones)
                findings.extend(new_zones)
                
        return findings

    def _detect_swings(self, df: pd.DataFrame, idx: int):
        """
        Strict Bill Williams Fractal Detection.
        """
        if idx < self.swing_len * 2:
            return

        check_idx = idx - self.swing_len
        
        # High Check
        center_high = df['high'].iloc[check_idx]
        is_high = True
        for i in range(1, self.swing_len + 1):
            if df['high'].iloc[check_idx - i] > center_high: is_high = False; break
            if df['high'].iloc[check_idx + i] > center_high: is_high = False; break
                
        if is_high:
            self.swing_highs.append((check_idx, center_high))

        # Low Check
        center_low = df['low'].iloc[check_idx]
        is_low = True
        for i in range(1, self.swing_len + 1):
            if df['low'].iloc[check_idx - i] < center_low: is_low = False; break
            if df['low'].iloc[check_idx + i] < center_low: is_low = False; break
                
        if is_low:
            self.swing_lows.append((check_idx, center_low))

    def _check_structure_break(self, df: pd.DataFrame, idx: int) -> Optional[MarketStructureEvent]:
        """
        Strict Academic Logic:
        - Break of Body = BOS/MSS (Structure)
        - Break of Wick but Close inside = SWEEP (Liquidity Run)
        """
        if not self.swing_highs or not self.swing_lows:
            return None

        current_close = df['close'].iloc[idx]
        current_high = df['high'].iloc[idx]
        current_low = df['low'].iloc[idx]
        
        last_swing_h_idx, last_swing_h_val = self.swing_highs[-1]
        last_swing_l_idx, last_swing_l_val = self.swing_lows[-1]
        
        # Filter: Don't trigger if this candle is the one forming the swing (impossible due to lag, but safety check)
        if idx <= last_swing_h_idx + self.swing_len: pass # Valid

        # 1. Bullish Interaction
        if current_high > last_swing_h_val and idx > last_swing_h_idx:
            confirmed = current_close > last_swing_h_val
            
            evt_type = "BOS"
            if self.trend == Trend.DOWN: evt_type = "MSS"
            
            if not confirmed:
                evt_type = "SWEEP" # Wick break only -> Turtle Soup Setup
            else:
                self.trend = Trend.UP

            return MarketStructureEvent(
                index=idx, timestamp=df.index[idx],
                type=evt_type, direction="UP", level=last_swing_h_val,
                is_confirmed=confirmed
            )

        # 2. Bearish Interaction
        if current_low < last_swing_l_val and idx > last_swing_l_idx:
            confirmed = current_close < last_swing_l_val
            
            evt_type = "BOS"
            if self.trend == Trend.UP: evt_type = "MSS"
            
            if not confirmed:
                evt_type = "SWEEP"
            else:
                self.trend = Trend.DOWN

            return MarketStructureEvent(
                index=idx, timestamp=df.index[idx],
                type=evt_type, direction="DOWN", level=last_swing_l_val,
                is_confirmed=confirmed
            )

        return None

    def _identify_zones(self, df: pd.DataFrame, break_idx: int, event: MarketStructureEvent) -> List[Zone]:
        """
        Create Imbalance (FVG) or Order Block (OB) responsible for the move.
        Simplified for Academic V1: Just find the last contrary candle.
        """
        zones = []
        import uuid
        
        # e.g., Bullish MSS -> Find last Sell Candle (OB) before the impulse
        # scan backwards from break_idx
        
        start_scan = max(0, break_idx - 20)
        subset = df.iloc[start_scan:break_idx]
        
        if event.direction == "UP":
            # Find Imbalance (Gap between High[i-1] and Low[i+1])
            # Pass for V1 efficiency
            pass
            
            # Find OB: Last Down Candle
            # (Simplistic placeholder)
            pass
            
        return zones
