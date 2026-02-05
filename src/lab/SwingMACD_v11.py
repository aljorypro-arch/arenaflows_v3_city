# ==============================================================================
# 🏛️ SOVEREIGN CORE LAW: SWINGMACD V11
# ------------------------------------------------------------------------------
# EVOLUTION FROM v10 → v11
# ADDING SOVEREIGN MARKET CONTEXT (market_intent)
# WITHOUT TOUCHING THE ROYAL SWING LOGIC.
# ==============================================================================
import pandas_ta as ta
import pandas as pd
import numpy as np
from datetime import datetime


class SwingMACD_v11:
    """
    🌊 SwingMACD v11 (The Sovereign Mind)

    Inherits ALL logic from v10 and adds:
    - Market Context Derivation
    - Unified Market Intent Language
    - Silent but Absolute Authority

    No Buy / Sell.
    No Targets.
    No Opinions.

    Only Truth.
    """

    def __init__(self, fast=12, slow=26, signal=9):
        self.fast = fast
        self.slow = slow
        self.signal = signal

    # --------------------------------------------------------------------------
    # 🧠 SOVEREIGN CONTEXT DERIVATION
    # --------------------------------------------------------------------------
    def derive_market_context(self, results, lookback=5):
        """
        Derives:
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
            "version": 11
        }

    # --------------------------------------------------------------------------
    # 📐 MAIN CALCULATION (UNCHANGED ROYAL LOGIC)
    # --------------------------------------------------------------------------
    def calculate(self, df):
        if df.empty:
            return []

        # 1️⃣ Calculate MACD
        macd_df = ta.macd(
            df['close'],
            fast=self.fast,
            slow=self.slow,
            signal=self.signal
        )

        if macd_df is None or macd_df.empty:
            return []

        col_macd = macd_df.columns[0]
        col_hist = macd_df.columns[1]
        col_sig = macd_df.columns[2]

        df = df.copy()
        df['macd'] = macd_df[col_macd]
        df['hist'] = macd_df[col_hist]
        df['signal'] = macd_df[col_sig]

        results = []
        prev_hist = 0

        # 2️⃣ Build Base Records + Coloring
        for _, row in df.iterrows():
            m = row['macd'] if not pd.isna(row['macd']) else 0
            h = row['hist'] if not pd.isna(row['hist']) else 0
            s = row['signal'] if not pd.isna(row['signal']) else 0

            if h >= 0:
                color = "#26a69a" if h >= prev_hist else "#b2dfdb"
            else:
                color = "#ef5350" if h <= prev_hist else "#ffcdd2"

            prev_hist = h

            ts = row.name if hasattr(row, 'name') and isinstance(row.name, (pd.Timestamp, datetime)) else row.get('timestamp', row.get('time', 'UNKNOWN'))
            
            results.append({
                "timestamp": ts,
                "macd": m,
                "signal": s,
                "histogram": h,
                "color": color,
                "swing_type": None,
                "price_at_swing": None,
                "hist_at_swing": None
            })

        # 3️⃣ Detect Swings (Zones Logic — UNTOUCHED)
        def process_zone(zone_indices, is_positive):
            if not zone_indices:
                return

            extreme_idx = -1
            extreme_val = -float('inf') if is_positive else float('inf')

            for idx in zone_indices:
                r = df.iloc[idx]
                if is_positive:
                    if r['high'] > extreme_val:
                        extreme_val = r['high']
                        extreme_idx = idx
                else:
                    if r['low'] < extreme_val:
                        extreme_val = r['low']
                        extreme_idx = idx

            if extreme_idx != -1:
                results[extreme_idx]['swing_type'] = (
                    "High Swing" if is_positive else "Low Swing"
                )
                results[extreme_idx]['price_at_swing'] = extreme_val
                results[extreme_idx]['hist_at_swing'] = results[extreme_idx]['histogram']

        current_zone = []
        is_positive_zone = None

        for i, item in enumerate(results):
            h = item['histogram']
            is_pos = h >= 0

            if is_positive_zone is None:
                is_positive_zone = is_pos
                current_zone.append(i)
            else:
                if is_pos == is_positive_zone:
                    current_zone.append(i)
                else:
                    process_zone(current_zone, is_positive_zone)
                    is_positive_zone = is_pos
                    current_zone = [i]

        if current_zone:
            process_zone(current_zone, is_positive_zone)

        # ----------------------------------------------------------------------
        # 🧠 ATTACH SOVEREIGN MARKET CONTEXT (v11)
        # ----------------------------------------------------------------------
        market_state = self.derive_market_context(results)
        if market_state:
            results[-1]["market_state"] = market_state

        return results
