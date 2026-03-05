
import json
import pandas as pd
from datetime import datetime

# Load Data
try:
    with open(r"d:\SovereignCanvas\arenaflows_v2_city\src\lab\forge\battle\battle_data_dump.json", "r") as f:
        data = json.load(f)
    
    # Assuming data key exists or it's a list
    # The log said: "Data Dumped to: ...battle_data_dump.json"
    # Usually it's a dict with symbol keys or just a list of klines.
    
    klines = []
    if isinstance(data, dict):
        # Look for BTCUSDT or similar
        for key in data:
            if isinstance(data[key], list):
                klines = data[key]
                break
    elif isinstance(data, list):
        klines = data

    if not klines:
        print("❌ No klines found in dump.")
        exit()

    # Convert to DataFrame for easier handling
    # Klines: [time, open, high, low, close, volume, ...]
    df = pd.DataFrame(klines, columns=['time', 'open', 'high', 'low', 'close', 'volume', 'stats', 'x', 'y', 'z', 'a', 'b'])
    df['time'] = pd.to_datetime(df['time'], unit='ms')
    df['low'] = df['low'].astype(float)
    df['close'] = df['close'].astype(float)
    df['high'] = df['high'].astype(float)

    # TARGET: 2025-12-28 18:35
    target_str = "2025-12-28 18:35:00"
    target_dt = pd.to_datetime(target_str)
    
    # Find index
    mask = df['time'] == target_dt
    if not mask.any():
        print(f"❌ Target time {target_str} not found.")
        # Print range
        print(f"Range: {df['time'].min()} to {df['time'].max()}")
        exit()
        
    idx = df[mask].index[0]
    
    # Analyze -10 to +5 candles
    start_idx = max(0, idx - 20)
    end_idx = min(len(df), idx + 5)
    
    subset = df.iloc[start_idx:end_idx].copy()
    
    entry_candle = df.iloc[idx]
    entry_price = entry_candle['close']
    
    # Find lowest low in the lookback (before entry)
    lookback = df.iloc[start_idx:idx+1] # Include current candle for low check? structure usually forms before
    lowest_low = lookback['low'].min()
    lowest_candle = lookback.loc[lookback['low'].idxmin()]
    
    diff = entry_price - lowest_low
    percent_late = (diff / lowest_low) * 100
    
    print(f"🔍 ANALYSIS FOR {target_str}")
    print(f"--------------------------------------------------")
    print(f"📉 Lowest Low:  {lowest_low:.2f} (at {lowest_candle['time']})")
    print(f"🎯 Entry Price: {entry_price:.2f} (at {entry_candle['time']})")
    print(f"⚠️ Lag/Slippage: {diff:.2f} USDT ({percent_late:.2f}%)")
    print(f"--------------------------------------------------")
    print("Candles Context:")
    for i, row in subset.iterrows():
        marker = "🟢 ENTRY" if i == idx else " "
        is_min = "📉 BOTTOM" if row['low'] == lowest_low else ""
        print(f"{row['time']} | O: {row['open']} H: {row['high']} L: {row['low']} C: {row['close']} | {marker} {is_min}")

except Exception as e:
    print(f"Error: {e}")
