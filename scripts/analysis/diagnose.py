import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10 as EngineV10
from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector as EngineVector
from src.data.data_vault import DataVault

def diagnose():
    vault = DataVault()
    df = vault.get_data("BTCUSDT", "5m").head(500)
    
    v10 = EngineV10().calculate(df)
    vec = EngineVector().calculate(df)
    
    with open("DIAGNOSE.txt", "w", encoding="utf-8") as f:
        f.write(f"V10 len: {len(v10)}, Vec len: {len(vec)}\n")
        
        for i in range(min(len(v10), len(vec))):
            r10 = v10[i]
            rv = vec[i]
            
            diffs = []
            if abs(r10['macd'] - rv['macd']) > 1e-8: diffs.append("MACD")
            if r10['color'] != rv['color']: diffs.append("COLOR")
            if r10['swing_type'] != rv['swing_type']: diffs.append("SWING")
            
            if diffs:
                f.write(f"Row {i} [{r10['timestamp']}]: DIFF in {diffs}\n")
                f.write(f"  V10: MACD={r10['macd']:.6f}, HIST={r10['histogram']:.6f}, COLOR={r10['color']}, SWING={r10['swing_type']}\n")
                f.write(f"  VEC: MACD={rv['macd']:.6f}, HIST={rv['histogram']:.6f}, COLOR={rv['color']}, SWING={rv['swing_type']}\n")

if __name__ == "__main__":
    diagnose()
