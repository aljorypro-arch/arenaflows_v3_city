from dataclasses import dataclass
from typing import List, Optional, Tuple, Literal
import pandas as pd
import pandas_ta as ta

@dataclass
class WaveSwing:
    index: int
    price: float
    type: Literal["HIGH", "LOW"]
    timestamp: any
    macd_hist: float
    wave_length_candles: int
    velocity: float = 0.0
    is_impulse: bool = False
    impurity_count: int = 0
    sub_waves: List['WaveSwing'] = None # For Layer 3 Merging

class MacdWaveCore:
    """
    Layer 1: The Bedrock.
    Streaming Swing Detection based on MACD Histogram Regimes.
    Layer 2: Atomic Characterization (Impulse Purity).
    
    Logic:
    - While MACD Hist > 0: We are in a GREEN block. Track strict Highest High.
    - While MACD Hist < 0: We are in a RED block. Track strict Lowest Low.
    - When Hist crosses 0: The previous block is "Sealed". The extreme point becomes a CONFIRMED SWING.
    """
    def __init__(self, fast=12, slow=26, signal=9):
        self.fast = fast
        self.slow = slow
        self.signal = signal
        
        # State
        self.current_regime = None # "GREEN" or "RED"
        self.regime_candles = [] # List of (idx, high, low, open, close, timestamp, hist_val)
        
        # Output
        self.swings: List[WaveSwing] = []
        self.last_sealed_swing: Optional[WaveSwing] = None

    def update(self, df: pd.DataFrame) -> Optional[WaveSwing]:
        """
        Feed the latest full dataframe (or append logic if optimized).
        For simplicity/robustness, we recalc last row MACD.
        Returns a NEW Swing if one was sealed on this candle.
        """
        if len(df) < self.slow + 10: return None
        
        # 1. Calc MACD (Optimized: only needed for last few rows strictly, but valid ta lib needs more)
        # Using pandas_ta accessors
        macd_df = df.ta.macd(fast=self.fast, slow=self.slow, signal=self.signal)
        if macd_df is None or macd_df.empty: return None
        
        # Identify Hist Column (usually 2nd or named MACDh_...)
        # pandas_ta returns columns like: MACD_12_26_9, MACDh_12_26_9, MACDs_12_26_9
        hist_col = [c for c in macd_df.columns if c.startswith("MACDh")][0]
        
        idx = len(df) - 1
        current_hist = macd_df[hist_col].iloc[-1]
        # print(f"DEBUG: Hist={current_hist}") # Debug Disabled
        timestamp = df.index[idx] if isinstance(df.index, pd.DatetimeIndex) else df['timestamp'].iloc[-1]
        
        open_p = float(df['open'].iloc[-1])
        high = float(df['high'].iloc[-1])
        low = float(df['low'].iloc[-1])
        close = float(df['close'].iloc[-1])
        
        # Determine Color
        new_color = "GREEN" if current_hist >= 0 else "RED"
        
        swing_found = None

        # Initialization
        if self.current_regime is None:
            self.current_regime = new_color
            self.regime_candles.append((idx, high, low, open_p, close, timestamp, current_hist))
            return None
            
        # 2. Check for Regime Change (Cross)
        if new_color != self.current_regime:
            # print(f"DEBUG: CROSS! {self.current_regime} -> {new_color}")
            # SEAL the old regime
            swing_found = self._seal_regime()
            
            # Start new regime
            self.current_regime = new_color
            self.regime_candles = [] # Clear
            
        # 3. Add current candle to buffer
        self.regime_candles.append((idx, high, low, open_p, close, timestamp, current_hist))
        
        return swing_found

    def _seal_regime(self) -> WaveSwing:
        """
        Find the extreme point in the buffered candles and solidify it as a Swing.
        Also categorize the move.
        """
        if not self.regime_candles: return None
        
        # Determine Type based on the Regime we just finished
        # If we were GREEN, we look for HIGH.
        # If we were RED, we look for LOW.
        
        is_green_block = (self.current_regime == "GREEN")
        
        best_candle = None
        best_price = -1.0 if is_green_block else 999999999.0
        
        # Purity Calculation
        impurity_count = 0
        
        for c in self.regime_candles:
            # Tuple: (idx, high, low, open, close, timestamp, hist)
            idx, h, l, o, cl, t, hist = c
            
            # Find Extreme
            if is_green_block:
                if h >= best_price:
                    best_price = h
                    best_candle = c
                    
                # Purity: In Green Block, Red Candles (Close < Open) are impurities
                if cl < o:
                    impurity_count += 1
            else: # Red Block
                if l <= best_price:
                    best_price = l
                    best_candle = c
                    
                # Purity: In Red Block, Green Candles (Close > Open) are impurities
                if cl > o:
                    impurity_count += 1
        
        # Calculate Velocity
        prev_price = self.swings[-1].price if self.swings else best_price
        price_delta = abs(best_price - prev_price)
        duration = len(self.regime_candles)
        velocity = (price_delta / max(1, duration)) if duration > 0 else 0
        
        # Classification
        is_impulse = False
        
        # Baseline Velocity (Avg of last 10)
        avg_velocity = 0
        if self.swings:
             recent = self.swings[-10:]
             avg_velocity = sum([s.velocity for s in recent]) / len(recent) if recent else velocity
        
        # Logic: 
        # 1. Must be reasonably fast (> 0.8 * avg) 
        # 2. Must be PURE (impurity <= 3)
        velocity_pass = velocity > (avg_velocity * 0.8)
        purity_pass = impurity_count <= 3
        
        if velocity_pass and purity_pass:
            is_impulse = True
            
        # Create Object
        swing_type = "HIGH" if is_green_block else "LOW"
        swing = WaveSwing(
            index=best_candle[0],
            price=best_price,
            type=swing_type,
            timestamp=best_candle[5], # index 5 is timestamp now
            macd_hist=best_candle[6], # index 6 is hist now
            wave_length_candles=len(self.regime_candles),
            velocity=velocity,
            is_impulse=is_impulse,
            impurity_count=impurity_count
        )
        # print(f"DEBUG: Sealed Swing {swing.index} Price={swing.price} Type={swing.type}")
        
        self.swings.append(swing)
        self.last_sealed_swing = swing
        return swing
        

class WaveMerger:
    """
    Layer 3: The Integrator (Fractal Merger).
    Merges smaller internal waves into Major Waves based on correction depth.
    
    Logic:
    - Iterate through a trend sequence (e.g., Bullish).
    - If a Correction (Down move) is found that is significantly larger 
      than the previous Correction in this same trend...
    - Then all moves prior to this large correction are merged into ONE Major Impulse.
    """
    def __init__(self, merge_factor: float = 1.5):
        self.merge_factor = merge_factor


    def simplify(self, swings: List[WaveSwing]) -> List[WaveSwing]:
        """
        Input: Stream of alternating Highs/Lows.
        Output: Stream of Major Highs/Lows (merged).
        """
        if len(swings) < 3: return swings
        
        # Iterative cleaning pass
        # We repeat until no more merges occur to handle cascading merges
        current_swings = swings.copy()
        
        while True:
            merged = self._single_pass_merge(current_swings)
            if len(merged) == len(current_swings):
                break
            current_swings = merged
            
        return current_swings

    def _single_pass_merge(self, swings: List[WaveSwing]) -> List[WaveSwing]:
        if len(swings) < 4: return swings
        
        simplified = []
        simplified.append(swings[0])
        simplified.append(swings[1])
        
        # We track limits of the current "Trend Leg"
        # Logic: If we see a correction that is DEEPER than the previous correction in the same direction,
        # we merge the previous two legs.
        
        i = 2
        while i < len(swings):
            p3 = swings[i]      # Current Point
            p2 = simplified[-1] # Previous Point
            p1 = simplified[-2] # Pivot Before Previous
            
            # Leg P1->P2 is the "Action"
            # Leg P2->P3 is the "Reaction" (Correction?)
            
            # Identify Trend Direction of P1->P2
            is_up = p2.price > p1.price
            
            # Calculate Depth of Reaction (P2->P3)
            reaction_depth = abs(p3.price - p2.price)
            
            # Look back for Previous Reaction in same direction
            # We need P0 (Pivot Before P1) to define Previous Reaction (P0->P1) ?
            # No, P0->P1 was Action? 
            # Sequence: P_start -> P_a (Action) -> P_b (Reaction) -> P_2 (Action) -> P_3 (Reaction)
            
            if len(simplified) >= 4:
                p0 = simplified[-3] # End of prev reaction
                p_minus_1 = simplified[-4] # Start of prev reaction? 
                
                # Check if P1->P2 continues the trend of P_minus_1 -> P0?
                # Zigzag: P_minus_1 -> P0 (Up), P0 -> P1 (Down), P1 -> P2 (Up), P2 -> P3 (Down)
                
                prev_trend_is_up = p0.price > p_minus_1.price
                
                if is_up == prev_trend_is_up:
                    # We are in the same trend sequence (Up, Down, Up, Down)
                    # Previous Reaction was P0->P1
                    prev_reaction_depth = abs(p1.price - p0.price)
                    
                    # MERGE CONDITION:
                    # If Current Reaction (P2->P3) > Factor * Previous Reaction (P0->P1)
                    if reaction_depth > prev_reaction_depth * self.merge_factor:
                        # MERGE DETECTED!
                        # The move P0 -> P1 -> P2 is noise inside the larger structure.
                        # We merge P_minus_1 -> P2 into ONE leg.
                        # Remove P0 and P1 from simplified.
                        
                        simplified.pop() # Remove P2
                        simplified.pop() # Remove P1
                        simplified.pop() # Remove P0
                        
                        # Current Top is now P_minus_1.
                        # We connect P_minus_1 -> P2 directly? 
                        # No, we connect P_minus_1 -> P2 (The new High/Low).
                        
                        # Wait, we need to extend the move from P_minus_1 to P2.
                        # Does P2 extend P_minus_1? 
                        # If UP: P2 > P0. Yes.
                        # So we append P2 back.
                        simplified.append(p2) # P_minus_1 -> P2 becomes the leg.
                        
                        # Now we handle P3 in next iteration (loop doesn't inc i, or we re-eval P3 vs new stack)
                        # We should re-evaluate P3 against the new stack context.
                        continue 
            
            simplified.append(p3)
            i += 1
            
        return simplified


@dataclass
class CascadeLevel:
    timeframe: str
    trend: Literal["BULLISH", "BEARISH"] 
    regime: Literal["GREEN", "RED"]
    last_swing_type: Literal["HIGH", "LOW"]
    velocity: float
    is_impulse: bool

class WaveCascade:
    """
    The Hierarchical Analyzer (Matryoshka Engine).
    Analyzes multiple timeframes to find resonance.
    """
    def __init__(self):
        pass
        
    def analyze(self, dfs: dict[str, pd.DataFrame]) -> dict[str, CascadeLevel]:
        """
        Input: Dictionary of {timeframe_name: dataframe}
        Output: Dictionary of {timeframe_name: CascadeLevel} analysis
        """
        results = {}
        
        for tf, df in dfs.items():
            if df is None or df.empty:
                results[tf] = None
                continue

            # 1. Run Core
            core = MacdWaveCore() 
            
            # Feed data
            # Optimization: If DF has 1000 rows, loop is fast enough (ms).
            # We assume df is properly loaded.
            # We do a simplified feed for Cascade to just get Current State.
            # But core needs history.
            
            # Assuming DF is just enough for analysis (e.g. 500 candles).
            # We simulate the stream to build state.
            start_idx = max(50, len(df) - 300) # Analyze last 300 candles max for speed
            
            # Pre-feed? No, update requires iterative feed to build regimes?
            # Actually, `update` logic: `current_regime` is stateful.
            # If we skip rows, we miss regime starts.
            # We MUST iterate from where valid data starts (e.g. 50).
            
            for i in range(50, len(df)):
                # Passing growing DF is slow (O(N^2)).
                # MacdWaveCore expects "Latest Full DF".
                # To be fast, we should optimize MacdWaveCore to accept "Next Candle" or use full calc.
                # Current MacdWaveCore.update does `df.ta.macd` on the slice.
                # This is very slow for large N.
                
                # For Cascade, we can just run it once on the FULL DF?
                # MacdWaveCore is designed for STREAMING (simulating live).
                # If we run it once on full DF, it only processes the LAST candle.
                # It won't find history of swings.
                
                # We need to run the loop.
                # To avoid O(N^2) slowness, we limit history to 500 candles.
                sub_df = df.iloc[0:i+1]
                core.update(sub_df)
                
            # 2. Extract State
            if not core.swings:
                results[tf] = None
                continue
                
            last_swing = core.swings[-1]
            current_regime = core.current_regime
            
            results[tf] = CascadeLevel(
                timeframe=tf,
                # Trend Definition: Green Regime = Bullish bias.
                trend="BULLISH" if current_regime == "GREEN" else "BEARISH", 
                regime=current_regime,
                last_swing_type=last_swing.type,
                velocity=last_swing.velocity,
                is_impulse=last_swing.is_impulse
            )
            
        return results

