
# ==============================================================================
# 🛡️ SOVEREIGN VERIFICATION SCRIPT
# ------------------------------------------------------------------------------
# Verifies the "Truth Layers" of SwingMACD Sovereign V3:
# 1. Structure Derivation (HH/HL/LH/LL)
# 2. State Recognition (ZigZag/Flat)
# 3. The 50% Barrier Law
# 4. Chrono-Efficiency (The Chord)
# ==============================================================================

import pandas as pd
import numpy as np
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../')))

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v3 import SwingMACD_Sovereign_V3

def create_synthetic_market_data():
    """
    Creates a market scenario:
    1. Impulse Up (Strong Efficiency)
    2. Corrective Down (Respecting 50%) -> Should remain BULLISH
    3. Impulse Up (Weak Efficiency - Chrono Fatigue) -> Should Trigger Warning
    4. Crash (Violating 50%) -> Should Trigger ALERT
    """
    data = []
    base_price = 100.0
    
    # 0. Initial Dip (to create a starting Low for velocity calc)
    for i in range(5):
        base_price -= 1.0
        data.append({'close': base_price, 'high': base_price+1, 'low': base_price-1, 'volume': 500})

    # 1. Strong Impulse Up (0 -> 100 bars)
    for i in range(20):
        base_price += 2.0 # Fast rise
        data.append({'close': base_price, 'high': base_price+1, 'low': base_price-1, 'volume': 1000})
        
    # 2. Correction Down (Respects 50% of move)
    # Move was 40 pts. 50% is 20 pts down. We go down 15 pts.
    for i in range(10):
        base_price -= 1.5
        data.append({'close': base_price, 'high': base_price+1, 'low': base_price-1, 'volume': 500})
        
    # 3. Impulse Up (Weak Efficiency - "The Chord" Warning)
    # Rising to a Higher High (above 140) but taking MUCH longer
    # Previous rise: 2.0 per bar.
    # We want velocity < 50% of 2.0 -> < 1.0 per bar.
    # Let's rise 30 points (to 155) over 40 bars -> 0.75 per bar.
    for i in range(40): 
        base_price += 0.75 
        data.append({'close': base_price, 'high': base_price+1, 'low': base_price-1, 'volume': 800})
        
    # 4. Crash (Violating 50%)
    for i in range(15):
        base_price -= 5.0 # Fast crash
        data.append({'close': base_price, 'high': base_price+1, 'low': base_price-1, 'volume': 2000})

    df = pd.DataFrame(data)
    
    # 👑 MANUAL ALIGNMENT: Force Histogram peaks at our Price Pivot points
    # This ensures Swing Detection (which uses Histogram) aligns with our Price Story
    df['histogram'] = 0.0
    
    # Pivot 0: Low at Index 4
    df.loc[2:6, 'histogram'] = [-0.5, -1.0, -1.5, -1.0, -0.5]

    # Pivot 1: High at Index 24 (End of Impulse 1)
    df.loc[22:26, 'histogram'] = [1.0, 1.5, 2.0, 1.5, 1.0]
    
    # Pivot 2: Low at Index 34 (End of Correction)
    df.loc[32:36, 'histogram'] = [-1.0, -1.5, -2.0, -1.5, -1.0]
    
    # Pivot 3: High at Index 74 (End of Slow Impulse)
    df.loc[72:76, 'histogram'] = [1.0, 1.5, 2.0, 1.5, 1.0]
    
    # Pivot 4: Low at Index 89 (End of Crash)
    # 5+20+10+40+15 = 90 bars. Indices 0..89.
    df.loc[85:89, 'histogram'] = [-1.0, -1.5, -2.0, -1.5, -1.0]
    
    return df

def run_verification():
    print("\n⚔️ STARTING SOVEREIGN V3 VERIFICATION ⚔️")
    print("==========================================")
    
    df = create_synthetic_market_data()
    
    # 👑 MOCK CLASS: Override MACD Calculation to preserve our Manual Histogram
    # This allows us to test the LOGIC (Structure, Efficiency) without fighting MACD lag.
    class MockSovereign(SwingMACD_Sovereign_V3):
        def _calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
            return df # Pass through, trusting manual 'histogram' column

    # Instantiate Mock
    sovereign = MockSovereign(debug=True)
    
    # Run Calculation
    results = sovereign.calculate(df, output_format='dataclass')
    
    context = results['market_context']
    swings = results['swings']
    
    print(f"\n📊 Generated {len(df)} candles.")
    print(f"📊 Detected {len(swings)} structural swings.\n")
    
    print("--- 1. STRUCTURAL DERIVATION (HH/HL/LH/LL) ---")
    for i, s in enumerate(swings):
        print(f"Index {s.index:<3} | Price {s.price:<7.2f} | Type {s.type:<4} | Structure: {s.structure:<4} | Velocity: {s.velocity:.4f} | Wetra: {s.wetra:.4f}")
    
        # Check Ratios if available
        if i > 1 and s.type == "HIGH" and swings[i-2].type == "HIGH":
            prev = swings[i-2]
            v_ratio = s.velocity / prev.velocity if prev.velocity else 0
            w_ratio = s.wetra / prev.wetra if prev.wetra else 0
            print(f"   >>> V-Ratio: {v_ratio:.2f} | W-Ratio: {w_ratio:.2f}")
        
    print("\n--- 2. CHRONO-EFFICIENCY (THE CHORD) ---")
    if context.chord_warning:
        print("✅ SUCCESS: Chrono-Fatigue Warning Triggered!")
        print(f"   Alert: {context.sovereign_alert}")
    else:
        print("❌ FAILURE: No Efficiency Warning detected (check logic).")

    print("\n--- 3. 50% BARRIER LAW ---")
    if not results['is_50_barrier_safe']:
        print("✅ SUCCESS: 50% Barrier Violation Detected!")
        print("   Status: UNSAFE - SOVEREIGN EXIT REQUIRED")
    else:
        print("⚠️ NOTE: 50% Barrier is Safe (Simulation might need adjustment if violation was expected).")

    print("\n--- 4. FINAL SOVEREIGN STATE ---")
    print(f"State:      {context.state}")
    print(f"Bias:       {context.bias}")
    print(f"Confidence: {context.confidence}")
    print("==========================================")

if __name__ == "__main__":
    run_verification()
