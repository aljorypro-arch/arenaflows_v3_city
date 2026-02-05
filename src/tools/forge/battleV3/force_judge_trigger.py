
import sys
import os
import pandas as pd
import numpy as np

# Adjust path to reach src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

from src.strategies.active.Judge_Sovereign_V3 import SwingSovereignCorrection_V3

def create_perfect_divergence_setup():
    """
    Creates a synthetic DataFrame with a TEXTBOOK Bearish Divergence.
    1. Base Trend: Bearish (Lower Highs/Lows generally, but here we test a specific pattern)
    2. We want to test 'SwingSovereignCorrection', which looks for A-B-C.
    
    Let's simulate a BULLISH setup (Buying the dip in an Uptrend):
    - Origin: Low
    - A: High (Impulse up)
    - B: Low (Retracement > 61.8%)
    - C: Current (Developing)
    
    Or a SNIPER setup:
    - Micro W Divergence at the bottom of B.
    """
    print("🧪 Generatng Synthetic 'Perfect Bullish SETUP' Data...")
    
    data = {
        'timestamp': [],
        'open': [], 'high': [], 'low': [], 'close': [], 'volume': []
    }
    
    base_price = 1000.0
    base_time = pd.Timestamp("2025-01-01 12:00:00")
    
    # ---------------------------------------------------------
    # 1. IMPULSE UP (Origin -> A)
    # ---------------------------------------------------------
    # Price triggers 'High Swing'
    for i in range(20):
        base_price += 10.0 
        data['timestamp'].append(base_time + pd.Timedelta(minutes=i*15))
        data['open'].append(base_price)
        data['high'].append(base_price + 5.0)
        data['low'].append(base_price - 2.0)
        data['close'].append(base_price + 4.0)
        data['volume'].append(1000.0)

    peak_price = base_price
    print(f"   📈 Point A (Peak): {peak_price}")

    # ---------------------------------------------------------
    # 2. RETRACEMENT (A -> B) - The Trap
    # ---------------------------------------------------------
    # We retrace down 70% (Running Flat territory)
    for i in range(20, 40):
        base_price -= 6.0 
        data['timestamp'].append(base_time + pd.Timedelta(minutes=i*15))
        data['open'].append(base_price)
        data['high'].append(base_price + 2.0)
        data['low'].append(base_price - 4.0)
        data['close'].append(base_price - 3.0)
        data['volume'].append(500.0)

    # ---------------------------------------------------------
    # 3. MICRO W FORMATION at B (The Trigger)
    # ---------------------------------------------------------
    # We create a double bottom with Divergence
    # Bottom 1
    base_price -= 2.0
    data['timestamp'].append(base_time + pd.Timedelta(minutes=40*15))
    data['open'].append(base_price)
    data['high'].append(base_price+1); data['low'].append(base_price-5)
    data['close'].append(base_price-4)
    data['volume'].append(200)
    
    low_1 = base_price - 5
    
    # Small bounce
    base_price += 5.0
    data['timestamp'].append(base_time + pd.Timedelta(minutes=41*15))
    data['open'].append(base_price); data['high'].append(base_price+1); data['low'].append(base_price-1); data['close'].append(base_price)
    data['volume'].append(200)

    # Bottom 2 (Higher Low in Momentum, Lower Low in Price usually, or similar)
    # Let's simple Double Bottom
    base_price -= 5.0
    data['timestamp'].append(base_time + pd.Timedelta(minutes=42*15))
    data['open'].append(base_price); data['high'].append(base_price+1); data['low'].append(low_1 + 1); data['close'].append(low_1 + 2) # Higher Low Price
    data['volume'].append(100) # Low Volume
    
    print(f"   📉 Point B (Bottom): ~{low_1}")

    df = pd.DataFrame(data)
    df.rename(columns={'timestamp': 'time'}, inplace=True)
    return df

def run_test():
    try:
        df = create_perfect_divergence_setup()
        
        # Import the Logic Class directly (Bypass Agent/Market async requirements)
        from src.strategies.active.Judge_Sovereign_V3 import SwingSovereignCorrection_V3
        
        print("\n⚖️ Summoning SwingSovereignCorrection_V3 (Logic Core)...")
        logic_engine = SwingSovereignCorrection_V3()
        
        print("🕵️ Analyzing Market Data...")
        results = logic_engine.detect_correction_pattern(df)
        
        if not results:
            print("❌ No results returned.")
            return

        last_analysis = results[-1].get('correction_analysis', {})
        signal = last_analysis.get('signal', 'UNKNOWN')
        flat_type = last_analysis.get('flat_type', 'UNKNOWN')
        
        print("\n" + "="*40)
        print(f"🧠 LOGIC VERDICT: {signal}")
        print(f"🧩 PATTERN: {flat_type}")
        print("="*40)
        
        if "PREPARE" in signal or "IMPULSE" in signal:
             print("\n✅ SUCCESS: Judge Detected the Setup!")
        else:
             print(f"\n⚠️ WARNING: Judge Rejected the Setup.")
             print(f"Reasoning: {last_analysis}")

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"❌ Test Crash: {e}")

if __name__ == "__main__":
    run_test()
