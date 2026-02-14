import pandas as pd
import numpy as np
import sys
import os

# Add the project root to sys.path
sys.path.append(r'd:\SovereignCanvas\arenaflows_v2_city\src\libraries\indicators\swingmacd')

from swingmacd_sovereign import SwingMACD_Sovereign

def run_upper_third_test():
    print("=" * 80)
    print("🧪 TESTING: UPPER THIRD DETECTION")
    print("=" * 80)
    
    # Generate Synthetic Data: Impulse Up (100 -> 200) then Correction (200 -> 180)
    # Range = 100. Lower 1/3 = 33.3. Retracement = 20 (20%).
    
    num_candles = 100
    prices = []
    
    # Part 1: Impulse Up (100 to 200) over 60 candles
    for i in range(60):
        prices.append(100 + (100 * i / 60) + np.random.normal(0, 0.5))
        
    # Part 2: Shallow Correction (200 down to 180) over 40 candles
    for i in range(40):
        prices.append(200 - (20 * i / 40) + np.random.normal(0, 0.5))
        
    df = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=num_candles, freq='5min'),
        'close': prices,
        'high': [p + 0.5 for p in prices],
        'low': [p - 0.5 for p in prices],
        'volume': np.random.randint(100, 1000, num_candles)
    })
    
    sovereign = SwingMACD_Sovereign()
    results = sovereign.calculate(df, output_format='dataclass', include_waves=True)
    
    waves = results['waves']
    print(f"Detected {len(waves)} waves.")
    
    for i, wave in enumerate(waves):
        print(f"\nWave {i}: {wave.wave_type}")
        print(f"  Start Price: {wave.price_start:.2f}")
        print(f"  Peak Price: {wave.price_peak:.2f}")
        print(f"  End Price: {wave.price_end:.2f}")
        print(f"  Retracement Ratio: {wave.retracement_ratio:.2%}")
        print(f"  Retracement Zone: {wave.retracement_zone}")
        print(f"  Is Shallow: {wave.is_shallow}")
        
    # Validation
    found_upper_third = any(w.retracement_zone == "UPPER_THIRD" for w in waves)
    if found_upper_third:
        print("\n✅ SUCCESS: Upper Third Correction Detected!")
    else:
        print("\n❌ FAILED: Upper Third Correction Not Detected.")

if __name__ == "__main__":
    run_upper_third_test()
