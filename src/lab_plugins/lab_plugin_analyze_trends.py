import os
import sys
from datetime import timedelta
from typing import Dict

import pandas as pd
import polars as pl
import subprocess
from pathlib import Path

# Add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if not mode or mode == 'FULL_RECONSTRUCTION':
        symbol = context.get('symbol', 'BTCUSDT')
        path = os.path.join(project_root, f"data/parquet_db/{symbol}_1m.parquet")
        
        # Verify file existence
        if not os.path.exists(path):
            print(f"File {path} not found")
            return {'status': 'error', 'message': f'File {path} not found'}
        
        # Read Parquet Data
        df = pl.read_parquet(path)
        
        # Resample Data to 1-hour intervals
        df_1h = df.resample('1h').agg([
            ('open', 'first'),
            ('high', 'max'),
            ('low', 'min'),
            ('close', 'last')
        ])
        
        print(f"\n--- Analysis for {symbol} ---")
        print(df_1h)
        return {'status': 'success', 'data': df_1h.to_pandas()}
    
    # Handle other modes if needed
    else:
        print(f"Mode {mode} not recognized. Performing FULL_RECONSTRUCTION.")
        return run_forensic({'symbol': symbol})

# Example usage
if __name__ == "__main__":
    context = {'mode': 'FULL_RECONSTRUCTION', 'symbol': 'BTCUSDT'}
    result = run_forensic(context)
    print(result)