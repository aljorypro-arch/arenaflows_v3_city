import pandas as pd
from datetime import datetime, timedelta
import os

def analyze_market():
    # Path to data
    parquet_path = r"data/parquet_db/BTCUSDT_1m.parquet"
    if not os.path.exists(parquet_path):
        print(f"File not found: {parquet_path}")
        return

    # Load data
    df = pd.read_parquet(parquet_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Filter last 3 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=3)
    mask = (df['timestamp'] >= start_date) & (df['timestamp'] <= end_date)
    df_3d = df.loc[mask].copy()

    if df_3d.empty:
        print("No data found for the last 3 days.")
        return

    # 1. Total Range Analysis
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

    # 2. Biggest Moves (Rolling 4H window)
    # Finding max pct change in any 4h window
    df_3d.set_index('timestamp', inplace=True)
    
    # Resample to 1H candles for clarity
    df_1h = df_3d.resample('1h').agg({'open':'first', 'high':'max', 'low':'min', 'close':'last'})
    
    print("\n🔍 Biggest 1-Hour Candles:")
    df_1h['pct_change'] = ((df_1h['close'] - df_1h['open']) / df_1h['open']) * 100
    df_1h['abs_change'] = df_1h['pct_change'].abs()
    
    top_moves = df_1h.nlargest(5, 'abs_change')
    for idx, row in top_moves.iterrows():
        print(f"   🕒 {idx}: {row['pct_change']:+.2f}%")

    # Check if any sustained move > 3% happened
    print("\n🧐 Verdict on User Question:")
    if total_movement > 3.0:
        print("   ✅ YES. There was a total range of >3%.")
        print("      However, we need to check if it was a single trend.")
    else:
        print("   ❌ NO. The total range was less than 3% (Choppy/Flat).")

if __name__ == "__main__":
    analyze_market()
