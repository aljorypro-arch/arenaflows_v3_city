import os
import sys
from datetime import timedelta
import pandas as pd
import subprocess
from typing import Dict

# Add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if not mode or mode == 'FULL_RECONSTRUCTION':
        # Load data from Parquet file
        def load_data(symbol):
            path = os.path.join(project_root, f"data/parquet_db/{symbol}_1m.parquet")
            return pd.read_parquet(path)
        
        # Resample to 4H candles and calculate percentage change
        def resample_and_calculate_changes(df):
            df_4h = df.resample('4H').agg({'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'})
            df_4h['pct_change'] = df_4h['close'].pct_change()
            return df_4h
        
        # Identify uptrend candidates
        def find_uptrends(df_4h):
            uptrend = df_4h['close'].rolling(window=6).apply(lambda x: (x[5]/x[0] - 1) > 0.05, raw=True)
            uptrend_dates = df_4h[uptrend == 1].index
            if not uptrend_dates.empty:
                start = uptrend_dates[0] - timedelta(days=2)
                end = uptrend_dates[0] + timedelta(days=2)
                return (start.strftime('%Y-%m-%d %H:%M'), end.strftime('%Y-%m-%d %H:%M'))
            return None
        
        # Identify downtrend candidates
        def find_downtrends(df_4h):
            downtrend = df_4h['close'].rolling(window=6).apply(lambda x: (x[5]/x[0] - 1) < -0.05, raw=True)
            downtrend_dates = df_4h[downtrend == 1].index
            if not downtrend_dates.empty:
                start = downtrend_dates[0] - timedelta(days=2)
                end = downtrend_dates[0] + timedelta(days=2)
                return (start.strftime('%Y-%m-%d %H:%M'), end.strftime('%Y-%m-%d %H:%M'))
            return None
        
        # Identify sideways candidates
        def find_sideways(df_4h):
            vol = df_4h['close'].rolling(window=12).std() / df_4h['close'].rolling(window=12).mean()
            sideways_dates = df_4h[vol < vol.quantile(0.1)].index
            if not sideways_dates.empty:
                start = sideways_dates[0] - timedelta(days=2)
                end = sideways_dates[0] + timedelta(days=2)
                return (start.strftime('%Y-%m-%d %H:%M'), end.strftime('%Y-%m-%d %H:%M'))
            return None
        
        # Main execution
        results = {}
        for symbol in ['BTCUSDT', 'ETHUSDT']:
            df = load_data(symbol)
            df_4h = resample_and_calculate_changes(df)
            
            uptrend_start, uptrend_end = find_uptrends(df_4h)
            downtrend_start, downtrend_end = find_downtrends(df_4h)
            sideways_start, sideways_end = find_sideways(df_4h)
            
            results[symbol] = {
                'uptrend': (uptrend_start, uptrend_end) if uptrend_start else None,
                'downtrend': (downtrend_start, downtrend_end) if downtrend_start else None,
                'sideways': (sideways_start, sideways_end) if sideways_start else None
            }
        
        return results
    
    # Default to FULL_RECONSTRUCTION mode if no specific mode is provided
    return run_forensic({'mode': 'FULL_RECONSTRUCTION'})

# Example usage
context = {'mode': 'FULL_RECONSTRUCTION'}
print(run_forensic(context))