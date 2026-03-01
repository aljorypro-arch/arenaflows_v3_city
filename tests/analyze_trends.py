import pandas as pd
import os

def analyze_trends(symbol):
    path = f'data/parquet_db/{symbol}_1m.parquet'
    if not os.path.exists(path):
        print(f"File {path} not found")
        return
    
    df = pd.read_parquet(path)
    # Resample to 1h for easier trend identification
    df_1h = df.resample('1h').agg({'open':'first', 'high':'max', 'low':'min', 'close':'last'})
    
    print(f"\n--- Analysis for {symbol} ---")
    print(df_1h)

analyze_trends('BTCUSDT')
analyze_trends('ETHUSDT')
