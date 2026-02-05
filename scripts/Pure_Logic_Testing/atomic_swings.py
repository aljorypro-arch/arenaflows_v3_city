import sys
import os
import pandas as pd
import numpy as np
import asyncio
from datetime import datetime

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10

class AtomicRadar:
    def __init__(self, symbol="BTCUSDT"):
        self.symbol = symbol
        self.engine = SwingMACD_v10()
        
    def load_data(self, file_path):
        print(f"📂 Loading Data for Radar Test: {file_path}")
        df = pd.read_parquet(file_path).reset_index()
        # Ensure timestamp is datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
        return df

    def run_analysis(self, df):
        print(f"📡 Scanning for Swings (Radar Mode)...")
        results = self.engine.calculate(df)
        
        swings = []
        for i, r in enumerate(results):
            if r.get('swing_type') is not None:
                swings.append({
                    'timestamp': df.iloc[i]['timestamp'],
                    'price': r['price_at_swing'],
                    'type': r['swing_type'],
                    'hist': r['hist_at_swing'],
                    'index': i
                })
        
        print(f"✅ Found {len(swings)} Swings in {len(df)} candles.")
        return pd.DataFrame(swings)

if __name__ == "__main__":
    radar = AtomicRadar()
    data_path = "data/parquet_db/BTCUSDT_15m.parquet"
    
    if not os.path.exists(data_path):
        print("❌ Data file not found!")
    else:
        df = radar.load_data(data_path).tail(2000).reset_index(drop=True)
        swings_df = radar.run_analysis(df)
        
        # Save for visualization
        os.makedirs("docs/REPORTS/PURE_LOGIC", exist_ok=True)
        out_path = "docs/REPORTS/PURE_LOGIC/atomic_swings.csv"
        swings_df.to_csv(out_path, index=False)
        print(f"💾 Atomic Swings saved to: {out_path}")
