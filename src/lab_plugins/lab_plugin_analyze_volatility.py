import os
import sys
from datetime import datetime, timedelta
import pandas as pd
import subprocess
import re

# Add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if not mode or mode == 'FULL_RECONSTRUCTION':
        parquet_path = os.path.join(project_root, "data/parquet_db/BTCUSDT_1m.parquet")
        
        # 1. Verify File Existence
        if not os.path.exists(parquet_path):
            print(f"File not found: {parquet_path}")
            return {"error": f"No data file found at {parquet_path}"}
        
        # 2. Load Data
        df = pd.read_parquet(parquet_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # 3. Filter Recent Data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=3)
        mask = (df['timestamp'] >= start_date) & (df['timestamp'] <= end_date)
        df_3d = df.loc[mask].copy()

        if df_3d.empty:
            print("No data found for the last 3 days.")
            return {"error": "No data found for the last 3 days"}
        
        # 4. Total Range Analysis
        min_price = df_3d['low'].min()
        max_price = df_3d['high'].max()
        total_movement = ((max_price - min_price) / min_price) * 100
        
        print("="*50)
        print(f"📊 Market Analysis (Last 3 Days)")
        print(f"   From: {start_date.strftime('%Y-%m-%d %H:%M')}")
        print(f"   To:   {end_date.strftime('%Y-%m-%d %H:%M')}")
        print("="*50)
        print(f"🔹 Lowest Price:  {min_price:.2f}")
        print(f"🔹 Highest Price: {max_price:.2f}")
        print(f"📈 Total Range:   {total_movement:.2f}%")
        print("-" * 50)

        # 5. Resample Data
        df_1h = df_3d.resample('1h').agg({'open':'first', 'high':'max', 'low':'min', 'close':'last'})
        
        # 6. Calculate Percentage Change
        df_1h['pct_change'] = ((df_1h['close'] - df_1h['open']) / df_1h['open']) * 100
        df_1h['abs_change'] = df_1h['pct_change'].abs()
        
        top_moves = df_1h.nlargest(5, 'abs_change')
        print("\n🔍 Biggest 1-Hour Candles:")
        for idx, row in top_moves.iterrows():
            print(f"   🕒 {idx}: {row['pct_change']:+.2f}%")

        # 7. Check for Sustained Move
        if total_movement > 3.0:
            print("   ✅ YES. There was a total range of >3%.")
            print("      However, we need to check if it was a single trend.")
        else:
            print("   ❌ NO. The total range was less than 3% (Choppy/Flat).")

    return {"analysis": "Market analysis completed"}

if __name__ == "__main__":
    context = {'mode': 'FULL_RECONSTRUCTION'}
    result = run_forensic(context)
    print(result)