import sys
import os
import pandas as pd
import numpy as np
import asyncio
from datetime import datetime
from tqdm import tqdm

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.strategies.Judge_Sovereign_Sweep import Judge_Sovereign_Sweep
from src.core.bus_v2_multisymbol import MultiSymbolMessageBus

class AtomicQuality:
    def __init__(self, symbol="BTCUSDT"):
        self.symbol = symbol
        self.bus = MultiSymbolMessageBus()
        self.judge = Judge_Sovereign_Sweep("Tester", self.bus)
        
    async def setup(self):
        await self.judge.setup()

    def load_data(self, file_path):
        print(f"📂 Loading Data for Quality Test: {file_path}")
        df = pd.read_parquet(file_path).reset_index()
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
        return df

    async def run_analysis(self, df):
        print(f"💎 Analyzing Quality Scores (Strict Structure Mode)...")
        
        # 1. Calculate all swings
        results = self.judge.engine.calculate(df)
        all_swings = [(idx, r) for idx, r in enumerate(results) if r.get('swing_type') is not None]
        
        quality_data = []

        # We look at each candidate P3
        for i in range(3, len(all_swings)):
            p3_idx, p3 = all_swings[i]
            p2_idx, p2 = all_swings[i-1]
            p1_idx, p1 = all_swings[i-2]
            
            s_type = p3['swing_type']
            current_price = p3['price_at_swing']
            current_hist = p3['hist_at_swing']
            
            # THE STRICTURE: P1 and P3 must be the same type
            if p1['swing_type'] == s_type:
                prev_price = p1['price_at_swing']
                prev_hist = p1['hist_at_swing']
                
                is_sweep = False
                is_div = False
                
                if "High" in s_type:
                    is_sweep = current_price > prev_price
                    is_div = current_hist < prev_hist
                else: # Low
                    is_sweep = current_price < prev_price
                    is_div = current_hist > prev_hist
                
                if is_sweep and is_div:
                    # --- CHRONOS CHECK ---
                    c_status = self.judge.chronos.check_access(df.iloc[p3_idx]['timestamp'])['status']
                    
                    # --- REPLICATE JUDGE QUALITY LOGIC ---
                    # 1. Divergence Depth (0-40)
                    div_strength = (1 - (abs(current_hist) / abs(prev_hist))) * 40
                    
                    # 2. Volume Exhaustion (0-20)
                    avg_vol = df.iloc[max(0, p3_idx-50):p3_idx+1]['volume'].mean()
                    current_vol = df.iloc[p3_idx]['volume']
                    vol_score = 20 if current_vol < avg_vol else (avg_vol / current_vol) * 20
                    
                    # 3. Velocity (0-40)
                    lookahead = 3
                    future_window = df.iloc[p3_idx : min(len(df), p3_idx + lookahead)]
                    if len(future_window) > 1:
                        if "High" in s_type:
                            drop_dist = current_price - future_window['close'].min()
                        else:
                            drop_dist = future_window['close'].max() - current_price
                        
                        time_dist = max(1, len(future_window) - 1)
                        velocity_score = min(40, (drop_dist / time_dist) * 10) 
                    else:
                        velocity_score = 0
                    
                    total_score = min(100, div_strength + vol_score + velocity_score)
                    
                    quality_data.append({
                        'timestamp': df.iloc[p3_idx]['timestamp'],
                        'type': s_type,
                        'price': current_price,
                        'div_score': div_strength,
                        'vol_score': vol_score,
                        'total': total_score,
                        'chronos': c_status,
                        'verdict': "PASS" if (total_score > 60 and c_status == "OPEN") else "REJECT"
                    })

        return pd.DataFrame(quality_data)

async def main():
    tester = AtomicQuality()
    await tester.setup()
    
    data_path = "data/parquet_db/BTCUSDT_15m.parquet"
    df = tester.load_data(data_path).tail(2000).reset_index(drop=True)
    
    q_df = await tester.run_analysis(df)
    
    os.makedirs("docs/REPORTS/PURE_LOGIC", exist_ok=True)
    out_path = "docs/REPORTS/PURE_LOGIC/atomic_quality.csv"
    q_df.to_csv(out_path, index=False)
    print(f"💾 Quality Report saved: {out_path}")
    
    if not q_df.empty:
        print("\n📊 Quality Summary:")
        print(q_df['verdict'].value_counts())
        print(f"Average Score: {q_df['total'].mean():.2f}%")

if __name__ == "__main__":
    asyncio.run(main())
