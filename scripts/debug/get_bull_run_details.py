import pandas as pd
import json

df = pd.read_parquet('data/parquet_db/BTCUSDT_5m.parquet')
start_ts = df.iloc[2772]['timestamp']
end_ts = df.iloc[3272]['timestamp']

result = {
    "start_timestamp": str(start_ts),
    "end_timestamp": str(end_ts),
    "total_5m_candles": 501,
    "total_15m_candles": 167
}

print(json.dumps(result, indent=4))
