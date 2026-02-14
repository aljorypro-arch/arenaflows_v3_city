import os
import sys
import pandas as pd
import numpy as np

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

def test_user_specific_pattern():
    print("🧪 Verifying [P4-P3-P2-P1-Current] Sequence with Virtual Recovery...")
    
    # 1. Prepare Data
    indices = np.arange(100)
    data = {
        'timestamp': pd.date_range(start='2026-01-01', periods=100, freq='5min'),
        'open': [64000] * 100,
        'high': [64000] * 100,
        'low': [64000] * 100,
        'close': [64000] * 100,
        'volume': [100] * 100
    }
    
    # User's Prices:
    # P4 (Virtual LS) @ index 5: 60000
    # P3 (High Swing) @ index 25: 66010
    # P2 (Low Swing) @ index 50: 63770.17
    # P1 (High Swing) @ index 75: 66826.5
    # Current (Low Swing) @ index 95: 64500
    
    data['low'][5] = 60000
    data['high'][25] = 66010
    data['low'][50] = 63770.17
    data['high'][75] = 66826.5
    data['low'][95] = 64500
    
    df = pd.DataFrame(data)
    df.set_index('timestamp', inplace=True)
    
    # 2. Histogram Zones to Trigger Swings
    # Note: Logic triggers High Swing in positive zones, Low Swing in negative zones.
    # To start with a "Natural High" (P3), the first zone must be POSITIVE.
    hist = np.zeros(100)
    
    # Zone 1 (0-35): POSITIVE -> Should find P3 (66010)
    hist[0:36] = 1.0
    
    # Zone 2 (36-65): NEGATIVE -> Should find P2 (63770.17)
    hist[36:66] = -1.0
    
    # Zone 3 (66-85): POSITIVE -> Should find P1 (66826.5)
    hist[66:86] = 1.0
    
    # Zone 4 (86-100): NEGATIVE -> Should find Current (64500)
    hist[86:100] = -1.0
    
    sovereign = SwingMACD_Sovereign()
    
    # Detect Swings
    df_with_swings = sovereign._detect_swings_vectorized(df, pd.Series(hist, index=df.index))
    
    # Prepare results
    results = []
    for i in range(len(df)):
        results.append({
            'timestamp': df.index[i],
            'macd': 0, 'signal': 0, 'histogram': hist[i],
            'color': "#26a69a" if hist[i] >= 0 else "#ef5350",
            'high': df['high'].iloc[i],
            'low': df['low'].iloc[i],
            'close': df['close'].iloc[i],
            'volume': 100,
            'swing_type': df_with_swings['swing_type'].iloc[i],
            'price_at_swing': df_with_swings['price_at_swing'].iloc[i],
            'hist_at_swing': df_with_swings['hist_at_swing'].iloc[i],
            'candle_index': i
        })

    # Extraction
    from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingPoint
    swing_points = [
        SwingPoint(
            index=i,
            timestamp=r['timestamp'],
            swing_type=r['swing_type'],
            price=r['price_at_swing'],
            histogram=r['hist_at_swing']
        )
        for i, r in enumerate(results) if r['swing_type']
    ]
    
    print("\n🔍 Natural Swings Detected:")
    for s in swing_points:
        print(f" - {s.swing_type} at index {s.index} | Price: {s.price}")

    # Inject
    print("\n💉 Applying Structural Recovery...")
    recovered_swings = sovereign._inject_virtual_swings(swing_points, df, pd.Series(hist, index=df.index))
    
    print("\n🧩 Swings After Recovery:")
    for s in recovered_swings:
        is_v = " [VIRTUAL]" if getattr(s, 'is_virtual', False) else ""
        print(f" - {s.swing_type} at index {s.index} | Price: {s.price}{is_v}")

    # Waves
    virtual_idx = next((s.index for s in recovered_swings if getattr(s, 'is_virtual', False)), None)
    waves = sovereign.analyze_wave_structure(df, pd.Series(hist, index=df.index), virtual_start_idx=virtual_idx)
    
    print("\n🌊 Wave Structure Analysis:")
    for idx, w in enumerate(waves):
        print(f"Wave {idx}: {w.wave_type} | Ratio: {w.retracement_ratio:.2%} | Zone: {w.retracement_zone}")

if __name__ == "__main__":
    test_user_specific_pattern()
