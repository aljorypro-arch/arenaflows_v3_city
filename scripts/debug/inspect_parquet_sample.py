import pandas as pd
import os

files = ['data/parquet_db/BTCUSDT_15m.parquet', 'data/parquet_db/BTCUSDT_5m.parquet', 'data/parquet_db/BTCUSDT_5m_corona.parquet']
for f in files:
    if os.path.exists(f):
        df = pd.read_parquet(f)
        print(f"\nFile: {f}")
        print(f"Columns: {df.columns.tolist()}")
        print(df.head())
        if 'timestamp' in df.columns:
            print(f"Timestamp range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        elif isinstance(df.index, pd.DatetimeIndex):
            print(f"Datetime Index range: {df.index.min()} to {df.index.max()}")
    else:
        print(f"File {f} not found.")
