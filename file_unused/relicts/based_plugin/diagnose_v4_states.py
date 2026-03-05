import pandas as pd
import sys
import os
from collections import Counter

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4

def diagnose_states():
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    data_path = os.path.join(project_root, "data", "flashback_data_15m.csv")
    
    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return

    print(f"📊 Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    # Simple engine run
    engine = SwingMACD_Sovereign_V4(debug=False)
    print("🧬 Running Sovereign V4 Engine...")
    results = engine.calculate(df, include_waves=True, output_format='dataclass')
    
    candles = results.get('candles', [])
    states = [c.get('market_state_name', 'UNDEFINED') for c in candles]
    
    # Statistics
    state_counts = Counter(states)
    
    print("\n" + "="*40)
    print("🔬 SOVEREIGN V4 STATE AUDIT")
    print("="*40)
    print(f"Total Candles analyzed: {len(candles)}")
    print("\nState Occurrences:")
    for state, count in state_counts.most_common():
        percentage = (count / len(candles)) * 100
        print(f" - {state:25}: {count:4} ({percentage:5.2f}%)")
    
    print("\n" + "="*40)
    
    # Check for Range detections specifically
    range_states = [s for s in states if "RANGE" in s or "FLAT" in s]
    # Filter out fallback RANGING_BULL/BEAR
    specific_ranges = [s for s in range_states if s not in ["RANGING_BULL", "RANGING_BEAR"]]
    
    if not specific_ranges:
        print("⚠️ WARNING: No specific RANGE (Contracting/Expanding/Flat) detected!")
        
        # Diagnostic: Look at the last few chains to see why
        print("\nStructure chains for last 20 candles:")
        for i in range(-20, 0):
            c = candles[i]
            print(f" Candle {len(candles)+i}: Chain={c.get('swing_structure_chain')} -> State={c.get('market_state_name')}")
    else:
        print(f"✅ Detection confirmed: {len(specific_ranges)} specific range-related candles found.")

if __name__ == "__main__":
    diagnose_states()
