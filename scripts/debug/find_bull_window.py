import pandas as pd
import os

df = pd.read_parquet('data/parquet_db/BTCUSDT_5m.parquet')
df['pct_change'] = df['close'].pct_change()

# Find a window of 500 candles with highest total return
window = 500
best_return = -1.0
best_start = None

for i in range(len(df) - window):
    ret = (df['close'].iloc[i+window] / df['close'].iloc[i]) - 1
    if ret > best_return:
        best_return = ret
        best_start = df.index[i]
        best_end = df.index[i+window]

print(f"Best Bullish Window found:")
print(f"  Start:  {best_start}")
print(f"  End:    {best_end}")
print(f"  Return: {best_return*100:.2f}%")
