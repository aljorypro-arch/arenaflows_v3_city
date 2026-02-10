
import os
import sys
import pandas as pd
import numpy as np

# Setup paths
ROOT_DIR = r'd:\SovereignCanvas\arenaflows_v2_city'
lib_path = os.path.join(ROOT_DIR, 'src/libraries/indicators/swingmacd')
if lib_path not in sys.path:
    sys.path.append(lib_path)

# Add web path for vault
sys.path.append(os.path.join(ROOT_DIR, 'src/web'))
from vault import DataVault

from swingmacd_vector import SwingMACD_Vector
from swingmacd_sovereign import SwingMACD_Sovereign

def deep_compare_real_data():
    print("⚖️ [SYSTEM] Fetching real data for deep comparison...")
    vault = DataVault()
    symbol = "BTCUSDT"
    tf = "15m"
    
    df = vault.get_data(symbol, timeframe=tf)
    if df.empty:
        print("❌ No real data found!")
        return

    print(f"📊 Analyzing {len(df)} real candles for {symbol} {tf}")

    # 1. Sovereign Results
    sm_sov = SwingMACD_Sovereign()
    res_sov = sm_sov.calculate(df)
    swings_sov = [r for r in res_sov if r.get('swing_type')]

    # 2. Vector Results
    sm_vec = SwingMACD_Vector()
    res_vec = sm_vec.calculate(df)
    swings_vec = [r for r in res_vec if r.get('swing_type')]

    print("\n--- SWING IDENTITY CHECK ---")
    print(f"Sovereign Swings: {len(swings_sov)}")
    print(f"Vector Swings:    {len(swings_vec)}")

    max_check = min(len(swings_sov), len(swings_vec), 20)
    print(f"\nComparing last {max_check} swings:")
    print(f"{'Time':<20} | {'Type':<12} | {'Sov Price':<12} | {'Vec Price':<12} | {'MATCH?'}")
    print("-" * 75)

    # Use the last N swings
    for i in range(1, max_check + 1):
        s_sov = swings_sov[-i]
        s_vec = swings_vec[-i]
        
        t_sov = s_sov.get('time') or s_sov.get('timestamp')
        t_vec = s_vec.get('time') or s_vec.get('timestamp')
        
        p_sov = s_sov['price_at_swing']
        p_vec = s_vec['price_at_swing']
        
        match = (abs(p_sov - p_vec) < 0.0001) and (str(t_sov) == str(t_vec))
        match_str = "✅ YES" if match else "❌ NO"
        
        print(f"{str(t_sov)[:20]:<20} | {s_sov['swing_type']:<12} | {p_sov:<12.2f} | {p_vec:<12.2f} | {match_str}")
        
        if not match:
             print(f"   ⚠️ DETAIL: Sov(Type={s_sov['swing_type']}, T={t_sov}) vs Vec(Type={s_vec['swing_type']}, T={t_vec})")

if __name__ == "__main__":
    deep_compare_real_data()
