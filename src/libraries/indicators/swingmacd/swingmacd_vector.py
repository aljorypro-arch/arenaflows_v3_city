# ==============================================================================
# 🏛️ SOVEREIGN CORE LOGIC: SWINGMACD VECTOR (THE LIGHTNING EDITION)
# ------------------------------------------------------------------------------
# RESTRICTED ACCESS: BASED ON V10 HONESTY - TRANSFORMED FOR SPEED.
# NO FOR-LOOPS. NO ITERROWS. PURE VECTORIZED MATHEMATICS.
# ==============================================================================
import pandas as pd
import numpy as np

class SwingMACD_Vector:
    """
    ⚡ SwingMACD Vector (Lightning Speed Architecture)
    
    MISSION: Exactly match V10 logic while achieving 50x processing speed.
    """
    
    def __init__(self, fast=12, slow=26, signal=9):
        self.fast = fast
        self.slow = slow
        self.signal = signal

    def derive_market_context(self, results):
        """
        Derives Sovereign Context from the LATEST state of vectorized results.
        """
        if len(results) < 10:
            return None

        last = results[-1]
        prev = results[-2]
        
        # Trend
        trend = "BULLISH" if last["macd"] > last["signal"] else "BEARISH"
        
        # Momentum Change
        momentum = "STRONG" if abs(last["histogram"]) > abs(results[-5]["histogram"]) else "WEAK"
        
        # Wave Logic
        if last["color"] == prev["color"] and abs(last["histogram"]) > abs(prev["histogram"]):
            wave = "IMPULSE"
        elif last["color"] != prev["color"] or abs(last["histogram"]) < abs(prev["histogram"]):
            wave = "CORRECTION"
        else:
            wave = "FLAT"

        # Bars since color change
        colors = [r['color'] for r in results]
        last_color = colors[-1]
        bars_since = 0
        for c in reversed(colors[:-1]):
            if c == last_color: bars_since += 1
            else: break

        # Market Intent
        if bars_since < 2: market_intent = "TRANSITION"
        elif wave == "IMPULSE" and momentum == "STRONG": market_intent = "TREND_CONTINUATION"
        elif wave == "CORRECTION": market_intent = "CORRECTION"
        else: market_intent = "RANGE"

        return {
            "trend": trend,
            "wave": wave,
            "momentum": momentum,
            "bars_since_change": bars_since,
            "market_intent": market_intent,
            "version": "4.0_VECTOR"
        }

    def calculate(self, df):
        if df.empty: return []

        # 🚀 1. VECTORIZED MACD
        close = df['close']
        ema_fast = close.ewm(span=self.fast, adjust=False).mean()
        ema_slow = close.ewm(span=self.slow, adjust=False).mean()
        macd = ema_fast - ema_slow
        signal = macd.ewm(span=self.signal, adjust=False).mean()
        hist = macd - signal
        
        # 🚀 2. VECTORIZED COLORING
        prev_hist = hist.shift(1).fillna(0)
        
        # Conditions for colors
        cond_strong_green = (hist >= 0) & (hist >= prev_hist)
        cond_weak_green = (hist >= 0) & (hist < prev_hist)
        cond_strong_red = (hist < 0) & (hist <= prev_hist)
        cond_weak_red = (hist < 0) & (hist > prev_hist)
        
        colors = np.where(cond_strong_green, "#26a69a", 
                 np.where(cond_weak_green, "#b2dfdb",
                 np.where(cond_strong_red, "#ef5350", "#ffcdd2")))

        # 🚀 3. VECTORIZED SWING DETECTION (Advanced Grouping)
        # Create zones based on histogram sign (Balanced with V10 is_pos = h >= 0)
        is_pos_mask = (hist >= 0)
        zone_id = (is_pos_mask != is_pos_mask.shift(1)).cumsum()
        
        # Prepare for output
        df_res = df.copy()
        df_res['macd'] = macd
        df_res['signal'] = signal
        df_res['histogram'] = hist
        df_res['color'] = colors
        df_res['swing_type'] = None
        df_res['price_at_swing'] = None
        df_res['hist_at_swing'] = None
        
        # High Swings (Positive Zones: hist >= 0)
        pos_mask = (hist >= 0)
        if pos_mask.any():
            # Filter to only positive zones and find indexes of max high per zone
            active_zones = df_res[pos_mask]
            if not active_zones.empty:
                high_swings = active_zones.groupby(zone_id[pos_mask])['high'].idxmax()
                df_res.loc[high_swings, 'swing_type'] = "High Swing"
                df_res.loc[high_swings, 'price_at_swing'] = df_res.loc[high_swings, 'high']
                df_res.loc[high_swings, 'hist_at_swing'] = df_res.loc[high_swings, 'histogram']

        # Low Swings (Negative Zones: hist < 0)
        neg_mask = (hist < 0)
        if neg_mask.any():
            active_zones = df_res[neg_mask]
            if not active_zones.empty:
                low_swings = active_zones.groupby(zone_id[neg_mask])['low'].idxmin()
                df_res.loc[low_swings, 'swing_type'] = "Low Swing"
                df_res.loc[low_swings, 'price_at_swing'] = df_res.loc[low_swings, 'low']
                df_res.loc[low_swings, 'hist_at_swing'] = df_res.loc[low_swings, 'histogram']

        # Convert to records safely
        if 'timestamp' in df_res.columns:
            df_export = df_res.reset_index(drop=True)
        else:
            df_export = df_res.reset_index()
            if 'index' in df_export.columns:
                df_export = df_export.rename(columns={'index': 'timestamp'})
            elif 'Date' in df_export.columns:
                df_export = df_export.rename(columns={'Date': 'timestamp'})
        results = df_export.to_dict('records')
        
        # Attach Market Context to the LAST item
        if results:
            context = self.derive_market_context(results)
            if context:
                results[-1]["market_state"] = context

        return results
