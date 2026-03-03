import pandas as pd
try:
    df = pd.read_parquet(r"D:\SovereignCanvas\arenaflows_v2_city\data\parquet_db\BTCUSDT_15m.parquet")
    print("Columns:", df.columns.tolist())
    print("First row:", df.iloc[0].to_dict())
except Exception as e:
    print(e)
