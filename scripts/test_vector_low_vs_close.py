
import pandas as pd
import numpy as np
import os
import sys

# Setup paths
ROOT_DIR = r'd:\SovereignCanvas\arenaflows_v2_city'
lib_path = os.path.join(ROOT_DIR, 'src/libraries/indicators/swingmacd')
if lib_path not in sys.path:
    sys.path.append(lib_path)

from swingmacd_vector import SwingMACD_Vector

def prove_bug():
    print("🔬 [TEST] Proving column logic in Vector engine...")
    
    # Create data with both lowercase and Titlecase columns to see if there is confusion
    data = {
        'open':  [100]*10,
        'high':  [110]*10,
        'low':   [90]*10,
        'close': [95]*10,
        'volume':[100]*10
    }
    # Force a specific low wick
    data['low'][5] = 50
    data['close'][5] = 95
    
    df = pd.DataFrame(data)
    # Mock some histogram values to ensure a negative zone covering index 5
    hist = pd.Series([-1]*10)
    
    sm = SwingMACD_Vector()
    # Let's see what Vector does internally by running its logic manually or via calculate
    # To get a negative zone in calculate, we need Macd < Signal
    # Let's just create 50 candles of downward trend
    close_vals = np.linspace(100, 50, 50)
    df_real = pd.DataFrame({
        'open': close_vals + 5,
        'high': close_vals + 10,
        'low':  close_vals - 10,
        'close': close_vals,
        'volume': [100]*50
    })
    # Target bar 40: huge wick
    df_real.loc[40, 'low'] = 10
    df_real.loc[40, 'close'] = 40
    
    res = sm.calculate(df_real)
    swings = [r for r in res if r.get('swing_type') == "Low Swing"]
    
    if not swings:
        print("❌ No Low Swing found in test data!")
        return

    s = swings[0]
    print(f"📍 Low Swing Found at price: {s['price_at_swing']}")
    print(f"   Bar Low: {s['low']}, Bar Close: {s['close']}")
    
    if s['price_at_swing'] == s['low'] and s['low'] == 10:
        print("✅ Vector correctly used LOW (10).")
    elif s['price_at_swing'] == s['close']:
        print("❌ ERROR: Vector used CLOSE.")
    else:
        print(f"❓ Unexpected: {s['price_at_swing']}")

if __name__ == "__main__":
    prove_bug()
