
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
from swingmacd_sovereign import SwingMACD_Sovereign

def super_test():
    print("🔬 [SUPER TEST] Real-world Logic Check...")
    
    # Create a candle with a huge LOWER wick
    # This bar MUST be the minimum of a negative zone
    data = {
        'open':  [100, 100, 100, 100, 100, 100, 100, 100, 100, 100],
        'high':  [110, 110, 110, 110, 110, 110, 110, 110, 110, 110],
        'low':   [90,  90,  90,  90,  90,  10,  90,  90,  90,  90], # Wick at 5 is 10
        'close': [95,  95,  95,  95,  95,  80,  95,  95,  95,  95], # Close at 5 is 80
        'volume':[100]*10
    }
    df = pd.DataFrame(data)
    df.index = pd.date_range("2026-01-01", periods=10, freq='15min')
    
    # We need to force a negative zone. 
    # Let's mock the calculate method or use a very long DF
    
    # Create 60 candles to ensure MACD stability
    many_df = pd.concat([df]*6).reset_index(drop=True)
    many_df['close'] = np.linspace(100, 50, 60) # Downward trend
    many_df['low'] = many_df['close'] - 5
    many_df['high'] = many_df['close'] + 5
    
    # Set bar 40 to have THE wick
    many_df.loc[40, 'low'] = 5
    many_df.loc[40, 'close'] = 30
    
    sm_vec = SwingMACD_Vector()
    sm_sov = SwingMACD_Sovereign()
    
    res_vec = sm_vec.calculate(many_df)
    res_sov = sm_sov.calculate(many_df)
    
    # Find the swing at or near bar 40
    sw_vec = [r for r in res_vec if r.get('swing_type') == "Low Swing"]
    sw_sov = [r for r in res_sov if r.get('swing_type') == "Low Swing"]
    
    print(f"Vector Swings Found: {len(sw_vec)}")
    print(f"Sovereign Swings Found: {len(sw_sov)}")
    
    if sw_vec:
        print(f"VEC Sample: Price={sw_vec[-1]['price_at_swing']}, Low={sw_vec[-1]['low']}, Close={sw_vec[-1]['close']}")
    if sw_sov:
        print(f"SOV Sample: Price={sw_sov[-1]['price_at_swing']}, Low={sw_sov[-1]['low']}, Close={sw_sov[-1]['close']}")

if __name__ == "__main__":
    super_test()
