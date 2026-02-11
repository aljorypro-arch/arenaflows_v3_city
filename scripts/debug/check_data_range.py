import pandas as pd
import os

files = ['data/parquet_db/BTCUSDT_15m.parquet', 'data/parquet_db/BTCUSDT_5m.parquet']
for f in files:
    if os.path.exists(f):
        df = pd.read_parquet(f)
        print(f"File: {f}")
        print(f"  Start: {df.index.min()}")
        print(f"  End:   {df.index.max()}")
        print(f"  Rows:  {len(df)}")
    else:
        print(f"File {f} not found.")
