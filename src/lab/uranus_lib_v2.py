import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Literal
from dataclasses import dataclass
from enum import Enum

# --- Data Structures based on Candle Ring Theory ---

class Trend(Enum):
    UP = "UP"
    DOWN = "DOWN"
    NEUTRAL = "NEUTRAL"

class ZoneType(Enum):
    ORDER_BLOCK = "ORDER_BLOCK"
    FVG = "FVG"
    IFVG = "IFVG"
    BREAKER = "BREAKER"

@dataclass
class MarketStructureEvent:
    index: int
    timestamp: pd.Timestamp
    type: Literal["BOS", "MSS", "SWEEP"]
    direction: Literal["UP", "DOWN"]
    level: float
    is_confirmed: bool  # True if body close, False if wick only (Fake MSS)
    description: str

@dataclass
class Zone:
    id: str
    type: ZoneType
    top: float
    bottom: float
    created_at_idx: int
    mitigated: bool = False
    mitigated_at_idx: Optional[int] = None
    subtype: str = "CLASSIC"  # e.g., "SWEEPER" for OB type 2

# --- Core Logic Class ---

class UranusLibrary:
    """
    The Physics Engine of Uranus.
    Detects BOS, MSS, Order Blocks, and FVGs based on strict CRT rules.
    """

    def __init__(self):
        self.swing_highs: List[Tuple[int, float]] = [] # (index, price)
        self.swing_lows: List[Tuple[int, float]] = []
        self.trend: Trend = Trend.NEUTRAL
        self.events: List[MarketStructureEvent] = []
        self.active_zones: List[Zone] = []
        
        # Configuration
        self.swing_len = 3  # Standard Fractal length (left/right)

    def process_candle(self, df: pd.DataFrame, current_idx: int) -> List[Dict]:
        """
        Process a single candle (live or backtest) and return new events/zones.
        Assuming df is full history up to current_idx.
        """
        new_findings = []
        
        # 1. Update Swings
        self._detect_swings(df, current_idx)
        
        # 2. Check Breaks (BOS/MSS)
        structure_event = self._check_structure_break(df, current_idx)
        if structure_event:
            self.events.append(structure_event)
            new_findings.append(structure_event)
            
            # If Structure Shift happens, look for the Responsible Order Block
            if structure_event.type in ["MSS", "BOS"]:
                ob = self._find_order_block(df, current_idx, structure_event)
                if ob:
                    self.active_zones.append(ob)
                    new_findings.append(ob)

        # 3. Detect FVG (Fair Value Gaps)
        fvg = self._detect_fvg(df, current_idx)
        if fvg:
            self.active_zones.append(fvg)
            new_findings.append(fvg)
            
        return new_findings

    def _detect_swings(self, df: pd.DataFrame, idx: int):
        """
        Identifies Bill Williams Fractals / Swings.
        Updated: Added logging to debug blindness.
        """
        # We confirm a swing at 'check_idx' which is 'swing_len' bars ago.
        # We need data from check_idx - swing_len to check_idx + swing_len
        # So current 'idx' must be at least check_idx + swing_len
        # check_idx = idx - self.swing_len
        
        if idx < self.swing_len * 2 + 1:
            return

        check_idx = idx - self.swing_len
        
        # High Check
        center_high = df['high'].iloc[check_idx]
        is_high = True
        for i in range(1, self.swing_len + 1):
            # Left side
            if df['high'].iloc[check_idx - i] > center_high:
                is_high = False; break
            # Right side
            if df['high'].iloc[check_idx + i] > center_high:
                is_high = False; break
                
        if is_high:
            self.swing_highs.append((check_idx, center_high))
            # print(f"  🏔️ Swing High Detected: {center_high} at {check_idx}")

        # Low Check
        center_low = df['low'].iloc[check_idx]
        is_low = True
        for i in range(1, self.swing_len + 1):
            if df['low'].iloc[check_idx - i] < center_low:
                is_low = False; break
            if df['low'].iloc[check_idx + i] < center_low:
                is_low = False; break
                
        if is_low:
            self.swing_lows.append((check_idx, center_low))
            # print(f"  🌋 Swing Low Detected: {center_low} at {check_idx}")

    def _check_structure_break(self, df: pd.DataFrame, idx: int) -> Optional[MarketStructureEvent]:
        """
        PRAGMATIC URANUS:
        Detects significant breaks of local pivots.
        """
        if not self.swing_highs or not self.swing_lows:
            return None

        current_close = df['close'].iloc[idx]
        
        # Get recent swings (last 3 to find nearest significant one)
        # Simplified: Just last one.
        last_swing_h_idx, last_swing_h_val = self.swing_highs[-1]
        last_swing_l_idx, last_swing_l_val = self.swing_lows[-1]
        
        # Filters: Breakout must happen *after* the swing formation index
        # (check_idx was idx-swing_len, so we need current_idx > check_idx)
        if idx <= last_swing_h_idx: return None
        if idx <= last_swing_l_idx: return None

        # 1. Bullish Breakout (BOS/MSS)
        if current_close > last_swing_h_val:
            # Check if this is a fresh break? (Simple debounce logic needed ideally)
            
            # Labeling: If we were in Downtrend, this is MSS. Else BOS.
            evt_type = "MSS" if self.trend == Trend.DOWN else "BOS"
            self.trend = Trend.UP
            
            return MarketStructureEvent(
                index=idx, timestamp=df.index[idx],
                type=evt_type, direction="UP", level=last_swing_h_val,
                is_confirmed=True, description=f"Bullish {evt_type} of {last_swing_h_val}"
            )

        # 2. Bearish Breakout
        if current_close < last_swing_l_val:
            evt_type = "MSS" if self.trend == Trend.UP else "BOS"
            self.trend = Trend.DOWN
            
            return MarketStructureEvent(
                index=idx, timestamp=df.index[idx],
                type=evt_type, direction="DOWN", level=last_swing_l_val,
                is_confirmed=True, description=f"Bearish {evt_type} of {last_swing_l_val}"
            )

        return None

    def _find_order_block(self, df: pd.DataFrame, current_idx: int, event: MarketStructureEvent) -> Optional[Zone]:
        """
        Finds the origin candle of the move. 
        Rules:
        - Bullish Move: Last Bearish Candle before the impulsive move up.
        - Bearish Move: Last Bullish Candle before the impulsive move down.
        """
        # Search backwards from breakout point
        scan_limit = 20
        target_color = "RED" if event.direction == "UP" else "GREEN"
        
        for i in range(1, scan_limit):
            lookback = current_idx - i
            if lookback < 0: break
            
            candle_open = df['open'].iloc[lookback]
            candle_close = df['close'].iloc[lookback]
            is_green = candle_close > candle_open
            
            # Found the candidate
            if (target_color == "RED" and not is_green) or (target_color == "GREEN" and is_green):
                
                # Validation: Does it define a range?
                # Simplified: Just grab the body + wick
                top = df['high'].iloc[lookback]
                bottom = df['low'].iloc[lookback]
                
                # CHECK TYPE 2: Did this candle sweep a previous minor low/high?
                # (Requires looking at candle before it). Logic for later refinement.
                subtype = "BULLISH" if target_color == "RED" else "BEARISH"

                return Zone(
                    id=f"OB_{lookback}",
                    type=ZoneType.ORDER_BLOCK,
                    top=top, bottom=bottom,
                    created_at_idx=lookback,
                    subtype=subtype
                )
        return None

    def _detect_fvg(self, df: pd.DataFrame, idx: int) -> Optional[Zone]:
        """
        Detects FVG in the 3-candle cluster [idx-2, idx-1, idx].
        """
        if idx < 2: return None
        
        # Candles
        c0 = df.iloc[idx-2] # First
        c1 = df.iloc[idx-1] # Middle (gap candle)
        c2 = df.iloc[idx]   # Third (validation)
        
        # Bullish FVG
        # c0 High < c2 Low
        if c2['low'] > c0['high'] and c1['close'] > c1['open']: # Green gap candle implied
            gap_top = c2['low']
            gap_bottom = c0['high']
            if gap_top > gap_bottom:
                return Zone(
                    id=f"FVG_UP_{idx}",
                    type=ZoneType.FVG,
                    top=gap_top, bottom=gap_bottom,
                    created_at_idx=idx,
                    subtype="BULLISH"
                )

        # Bearish FVG
        # c0 Low > c2 High
        if c2['high'] < c0['low'] and c1['close'] < c1['open']:
            gap_top = c0['low']
            gap_bottom = c2['high']
            if gap_top > gap_bottom:
                return Zone(
                    id=f"FVG_DOWN_{idx}",
                    type=ZoneType.FVG,
                    top=gap_top, bottom=gap_bottom,
                    created_at_idx=idx,
                    subtype="BEARISH"
                )
                
        return None
