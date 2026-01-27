# ==============================================================================
# 🏛️ SOVEREIGN CORE LAW: SWINGMACD V10 (IMPROVED - RESTORED)
# ------------------------------------------------------------------------------
# THIS FILE IS DESIGNATED AS A "HIDDEN SOLDIER" (CORE FOUNDATION).
# ANY MODIFICATION REQUIRES EXPLICIT ROYAL DECREE. 
# PROTECTING THE LOGIC OF MONETARY CYCLES AND MOMENTUM SWINGS.
# ==============================================================================
import pandas as pd
import numpy as np

class SwingMACD_v10:
    """
    🌊 SwingMACD v10 (The Royal Indicator - Enhanced)
    
    Logic:
    1. Calculate Standard MACD (12, 26, 9).
    2. Color Histogram based on Momentum (Slope).
    3. DETECT SWINGS (The King's Logic):
       - GREEN Histogram Zone (hist > 0): Find the candle with the HIGHEST HIGH in this zone. -> Mark as "High Swing".
       - RED Histogram Zone (hist < 0): Find the candle with the LOWEST LOW in this zone. -> Mark as "Low Swing".
    4. Provide Hist Value at Swing for divergence analysis.
    5. DERIVE MARKET CONTEXT (Sovereign Layer):
       - Trend, Wave Type, Momentum Strength, Market Intent.
    """
    
    def __init__(self, fast=12, slow=26, signal=9):
        self.fast = fast
        self.slow = slow
        self.signal = signal

    def derive_market_context(self, results, lookback=5):
        """
        Derives Sovereign Context from Swing Results:
        - trend
        - wave
        - momentum
        - bars_since_change
        - market_intent
        """
        if len(results) < lookback:
            return None

        recent = results[-lookback:]
        last = recent[-1]
        prev = recent[-2]

        # 1️⃣ Trend (MACD vs Signal)
        trend = "BULLISH" if last["macd"] > last["signal"] else "BEARISH"

        # 2️⃣ Momentum (Histogram expansion / contraction)
        momentum = (
            "STRONG"
            if abs(last["histogram"]) > abs(recent[0]["histogram"])
            else "WEAK"
        )

        # 3️⃣ Wave Type (Impulse / Correction / Flat)
        if last["color"] == prev["color"] and abs(last["histogram"]) > abs(prev["histogram"]):
            wave = "IMPULSE"
        elif last["color"] != prev["color"] or abs(last["histogram"]) < abs(prev["histogram"]):
            wave = "CORRECTION"
        else:
            wave = "FLAT"

        # 4️⃣ Bars since color change (Transition detector)
        bars_since_change = 0
        last_color = last["color"]

        for r in reversed(recent[:-1]):
            if r["color"] == last_color:
                bars_since_change += 1
            else:
                break

        # 5️⃣ Market Intent (Unified Court Language)
        if bars_since_change < 2:
            market_intent = "TRANSITION"
        elif wave == "IMPULSE" and momentum == "STRONG":
            market_intent = "TREND_CONTINUATION"
        elif wave == "CORRECTION" and momentum == "WEAK":
            market_intent = "CORRECTION"
        elif wave == "FLAT":
            market_intent = "RANGE"
        else:
            market_intent = "TRANSITION"

        return {
            "trend": trend,
            "wave": wave,
            "momentum": momentum,
            "bars_since_change": bars_since_change,
            "market_intent": market_intent,
            "version": 10
        }

    def calculate(self, df):
        if df.empty:
            return []

        # 1. Calc MACD (Manual EMA Implementation - Independence Force)
        close = df['close']
        
        # EMA Formula: (Close - Prev EMA) * Multiplier + Prev EMA
        # Pandas .ewm handles this perfectly
        ema_fast = close.ewm(span=self.fast, adjust=False).mean()
        ema_slow = close.ewm(span=self.slow, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=self.signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        # Merge to main df for easier iteration
        df = df.copy()
        df['macd'] = macd_line
        df['hist'] = histogram
        df['signal'] = signal_line
        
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
                "timestamp": row.get('timestamp', row.get('time')),
                "macd": m,
                "signal": s,
                "histogram": h,
                "color": color,
                "high": row['high'],
                "low": row['low'],
                "close": row['close'],
                "volume": row['volume'],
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

        # ----------------------------------------------------------------------
        # 🧠 ATTACH SOVEREIGN MARKET CONTEXT (Improved v10)
        # ----------------------------------------------------------------------
        market_state = self.derive_market_context(results)
        if market_state:
            results[-1]["market_state"] = market_state

        return results
