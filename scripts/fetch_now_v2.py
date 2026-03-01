import os
import pandas as pd
import requests
from datetime import datetime
import time

def fetch_and_merge():
    # 1. Load existing data
    base_file = r"D:\SovereignCanvas\arenaflows_v2_city\data\data_6h_T15m.csv"
    output_file = r"D:\SovereignCanvas\arenaflows_v2_city\data\data_6h_T15m_NOW.csv"
    
    print(f"📂 Reading base file: {base_file}")
    df_old = pd.read_csv(base_file) # سيستخدم الترويسة تلقائياً
    
    last_time_str = df_old.iloc[-1, 0] # العمود الأول هو الوقت
    print(f"⏰ Last timestamp in file: {last_time_str}")
    
    # 2. Fetch missing data from Binance
    url = "https://api.binance.com/api/v3/klines"
    # Start fetching from the next candle after last_time_str
    start_dt = datetime.strptime(last_time_str, "%Y-%m-%d %H:%M:%S")
    start_ts = int(start_dt.timestamp() * 1000) + (15 * 60 * 1000) # +15 minutes
    end_ts = int(time.time() * 1000)
    
    print(f"🚀 Fetching from {datetime.fromtimestamp(start_ts/1000)}...")
    
    params = {
        "symbol": "BTCUSDT",
        "interval": "15m",
        "startTime": start_ts,
        "limit": 1000
    }
    response = requests.get(url, params=params)
    data = response.json()
    
    if not data:
        print("❌ No new data found.")
        df_old.to_csv(output_file, index=False, header=False)
        return

    new_klines = []
    for k in data:
        t = datetime.fromtimestamp(k[0]/1000).strftime('%Y-%m-%d %H:%M:%S')
        new_klines.append([t, k[1], k[2], k[3], k[4], k[5]])
    
    df_new = pd.DataFrame(new_klines, columns=df_old.columns) # استخدام نفس الأعمدة
    print(f"✅ Fetched {len(df_new)} new candles.")
    
    # 3. Merge and Save
    df_final = pd.concat([df_old, df_new], ignore_index=True)
    df_final.to_csv(output_file, index=False, header=True) # حفظ مع الترويسة
    print(f"💾 Saved updated data to: {output_file}")
    print(f"📊 Final total candles: {len(df_final)}")

if __name__ == "__main__":
    fetch_and_merge()
