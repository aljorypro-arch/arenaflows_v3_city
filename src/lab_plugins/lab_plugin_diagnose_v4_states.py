import os
import sys
from collections import Counter
import pandas as pd
from subprocess import run

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4

def run_forensic(context: dict) -> dict:
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    if mode == 'FULL_RECONSTRUCTION':
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
        data_path = os.path.join(project_root, "data", "flashback_data_15m.csv")
        
        if not os.path.exists(data_path):
            return {"error": f"Data file not found: {data_path}"}
        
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
        
        return {
            "total_candles": len(candles),
            "state_counts": state_counts,
            "specific_range_states": specific_ranges
        }
    else:
        return {"error": f"Unknown mode: {mode}"}

if __name__ == "__main__":
    context = {}
    result = run_forensic(context)
    print(result)