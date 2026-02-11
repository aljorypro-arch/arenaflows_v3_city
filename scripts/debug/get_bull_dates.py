import pandas as pd

df = pd.read_parquet('data/parquet_db/BTCUSDT_5m.parquet')
print(f"Index 2772: {df.index[2772]}")
print(f"Index 3272: {df.index[3272]}")
