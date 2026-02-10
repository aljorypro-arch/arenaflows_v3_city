
import os
import sys
import pandas as pd
import numpy as np

# Setup paths
ROOT_DIR = r'd:\SovereignCanvas\arenaflows_v2_city'
lib_path = os.path.join(ROOT_DIR, 'src/libraries/indicators/swingmacd')
if lib_path not in sys.path:
    sys.path.append(lib_path)

from swingmacd_vector import SwingMACD_Vector

# Mock data (since I can't easily call vault here without full setup)
def test_repro():
    data = {
        'time': pd.to_datetime(['2026-02-09 20:00', '2026-02-09 20:15', '2026-02-09 20:30', '2026-02-09 20:45']),
        'open': [50000, 50100, 49900, 49800],
        'high': [50200, 50300, 50100, 50000],
        'low': [49800, 49900, 49700, 49600],
        'close': [50100, 49900, 49800, 49900],
        'volume': [10, 20, 15, 25]
    }
    df = pd.DataFrame(data)
    
    print("Columns in mock DF:", df.columns.tolist())
    
    sm = SwingMACD_Vector()
    results = sm.calculate(df)
    
    print("First record keys:", results[0].keys() if results else "Empty")
    
    formatted_swings = []
    for r in results:
        if r.get('swing_type'):
            # This is where main.py might fail
            if 'time' in r:
                ts = r['time']
                print(f"Found 'time' in record: {ts}")
            elif 'timestamp' in r:
                ts = r['timestamp']
                print(f"Found 'timestamp' in record: {ts}")
            elif 'index' in r:
                ts = r['index']
                print(f"Found 'index' in record: {ts}")
            else:
                print(f"ERROR: No time key found in record. Available keys: {list(r.keys())}")

if __name__ == "__main__":
    test_repro()
