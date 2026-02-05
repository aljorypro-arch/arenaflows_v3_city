import sys
import os
import pandas as pd
import numpy as np
import asyncio
from datetime import datetime

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.strategies.Judge_Sovereign_Sweep import Judge_Sovereign_Sweep
from src.core.bus_v2_multisymbol import MultiSymbolMessageBus

class AtomicGeometry:
    def __init__(self, symbol="BTCUSDT"):
        self.symbol = symbol
        self.bus = MultiSymbolMessageBus()
        self.judge = Judge_Sovereign_Sweep("Tester", self.bus)
        
    async def setup(self):
        await self.judge.setup()

    def load_data(self, file_path):
        print(f"📂 Loading Data for Geometry Test: {file_path}")
        df = pd.read_parquet(file_path).reset_index()
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
        return df

    async def run_analysis(self, df):
        print(f"📐 Analyzing Geometry (Turbo Mode)...")
        results = []
        
        # 1. Calculate all swings once for the whole dataset
        all_results = self.judge.engine.calculate(df)
        
        # 2. Filter only candles that have a swing
        swing_indices = [i for i, r in enumerate(all_results) if r.get('swing_type') is not None]
        
        from tqdm import tqdm
        for i in tqdm(swing_indices, desc="🔎 Checking Sweep Conditions"):
            last_swing = all_results[i]
            s_type = last_swing['swing_type']
            current_price = last_swing['price_at_swing']
            current_hist = last_swing['hist_at_swing']
            
            # Find previous swing of SAME type
            prev_swing = None
            # Search backwards from the current swing index
            for prev_idx in reversed(swing_indices):
                if prev_idx < i:
                    if all_results[prev_idx]['swing_type'] == s_type:
                        prev_swing = all_results[prev_idx]
                        break
            
            if prev_swing:
                prev_price = prev_swing['price_at_swing']
                prev_hist = prev_swing['hist_at_swing']
                
                is_sweep = False
                is_div = False
                
                if "High" in s_type:
                    is_sweep = current_price > prev_price
                    is_div = current_hist < prev_hist
                else: # Low
                    is_sweep = current_price < prev_price
                    is_div = current_hist > prev_hist
                
                if is_sweep and is_div:
                    results.append({
                        'timestamp': df.iloc[i]['timestamp'],
                        'type': s_type,
                        'price': current_price,
                        'is_geometry_valid': True
                    })

        print(f"\n✅ Found {len(results)} Geometry-Valid Signals.")
        return pd.DataFrame(results)

async def main():
    tester = AtomicGeometry()
    await tester.setup()
    
    data_path = "data/parquet_db/BTCUSDT_15m.parquet"
    df = tester.load_data(data_path).tail(2000).reset_index(drop=True)
    
    geo_df = await tester.run_analysis(df)
    
    os.makedirs("docs/REPORTS/PURE_LOGIC", exist_ok=True)
    out_path = "docs/REPORTS/PURE_LOGIC/atomic_geometry.csv"
    geo_df.to_csv(out_path, index=False)
    print(f"💾 Geometry Report saved: {out_path}")

if __name__ == "__main__":
    asyncio.run(main())
