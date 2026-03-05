import os
import sys
import pandas as pd
from datetime import datetime, timedelta

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data.data_vault import DataVault
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4

def debug_v4_states():
    vault = DataVault()
    symbol = "BTCUSDT"
    
    info = vault.get_data_info(symbol)
    end_date = info['end_date']
    start_date = end_date - timedelta(days=14)
    
    df_15m = vault.get_data(symbol, "15m", start_date=start_date, end_date=end_date)
    engine_v4 = SwingMACD_Sovereign_V4()
    
    found_states = {}
    
    print(f"Checking states for {len(df_15m)} candles...")
    
    for i in range(50, len(df_15m)):
        history_df = df_15m.iloc[max(0, i-200):i+1].copy()
        output = engine_v4.calculate(history_df, output_format='dataclass')
        
        ctx = output.get('market_context')
        state = ctx.state if ctx else "UNDEFINED"
        found_states[state] = found_states.get(state, 0) + 1
        
        if state == "ZIGZAG_BULL":
            print(f"Found ZIGZAG_BULL at {df_15m.index[i]}")

    print("\nSummary of states found:")
    for state, count in found_states.items():
        print(f"{state}: {count}")

if __name__ == "__main__":
    debug_v4_states()
