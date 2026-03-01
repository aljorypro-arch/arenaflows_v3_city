import os
import sys
import pandas as pd
import numpy as np
import time
from datetime import datetime
import subprocess

# Setup paths
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

# Import both engines
from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

def run_forensic(context: dict) -> dict:
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    print("⚖️ [SYSTEM] Initializing Sovereign vs Vector Swing Comparison...")
    
    # 1. Generate Synthetic Data (for clean testing)
    t = np.linspace(0, 10, 500)
    close = 50000 + 1000 * np.sin(t) + np.random.normal(0, 50, 500)
    high = close + 100
    low = close - 100
    open_p = close + np.random.normal(0, 20, 500)
    
    df = pd.DataFrame({
        'time': pd.date_range(start='2026-01-01', periods=500, freq='15min'),
        'open': open_p,
        'high': high,
        'low': low,
        'close': close,
        'volume': np.random.randint(100, 1000, 500)
    })

    print(f"📊 Testing with {len(df)} candles.")

    # 2. Test Vector Engine
    sm_vector = SwingMACD_Vector()
    start_time = time.time()
    res_vector = sm_vector.calculate(df)
    vector_dur = (time.time() - start_time) * 1000
    
    swings_vector = [r for r in res_vector if r.get('swing_type')]
    
    # 3. Test Sovereign Engine
    sm_sovereign = SwingMACD_Sovereign()
    start_time = time.time()
    res_sovereign = sm_sovereign.calculate(df)
    sovereign_dur = (time.time() - start_time) * 1000
    
    swings_sovereign = [r for r in res_sovereign if r.get('swing_type')]

    # 4. Compare Results
    print("\n--- PERFORMANCE ---")
    print(f"⚡ Vector Execution: {vector_dur:.2f} ms")
    print(f"👑 Sovereign Execution: {sovereign_dur:.2f} ms")

    print("\n--- SWING ACCURACY ---")
    print(f"🔹 Vector Swings Found: {len(swings_vector)}")
    print(f"🔸 Sovereign Swings Found: {len(swings_sovereign)}")

    # Detailed Mismatch Check
    mismatches = 0
    max_to_compare = min(len(swings_vector), len(swings_sovereign))
    
    print("\n--- SAMPLE PRICE COMPARISON (First 10 Swings) ---")
    print(f"{'Index':<6} | {'Type':<12} | {'Vector Price':<15} | {'Sov. Price':<15} | {'Match?'}")
    print("-" * 65)
    
    for i in range(max_to_compare):
        v = swings_vector[i]
        s = swings_sovereign[i]
        
        matches = v['price_at_swing'] == s['price_at_swing']
        if i < 10:
            match_str = "✅ YES" if matches else "❌ NO"
            print(f"{i:<6} | {v['swing_type']:<12} | {v['price_at_swing']:<15.2f} | {s['price_at_swing']:<15.2f} | {match_str}")
            
        if not matches or v['swing_type'] != s['swing_type']:
            mismatches += 1

    if mismatches == 0 and len(swings_vector) == len(swings_sovereign):
        print("\n✅ [FINAL VERDICT] ALL price_at_swing VALUES MATCH PERFECTLY! ⚖️")
    else:
        print(f"\n⚠️ [VERDICT] Found {mismatches} price or logic mismatches.")

    result = {
        'vector_execution_time': vector_dur,
        'sovereign_execution_time': sovereign_dur,
        'vector_swings_found': len(swings_vector),
        'sovereign_swings_found': len(swings_sovereign),
        'mismatches': mismatches
    }
    
    return result

if __name__ == "__main__":
    run_forensic({'mode': 'FULL_RECONSTRUCTION'})