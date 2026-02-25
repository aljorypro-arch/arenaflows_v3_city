
import os
import pandas as pd
import requests
from datetime import datetime
import time

def fetch_binance_data(symbol="BTCUSDT", interval="15m", start_str="2026-02-15 10:46:04"):
    url = "https://api.binance.com/api/v3/klines"
    start_ts = int(datetime.strptime(start_str, "%Y-%m-%d %H:%M:%S").timestamp() * 1000)
    end_ts = int(time.time() * 1000)
    
    all_klines = []
    current_start = start_ts
    
    print(f"🚀 Fetching {symbol} {interval} since {start_str}...")
    
    while current_start < end_ts:
        params = {
            "symbol": symbol,
            "interval": interval,
            "startTime": current_start,
            "limit": 1000
        }
        response = requests.get(url, params=params)
        data = response.json()
        
        if not data:
            break
            
        all_klines.extend(data)
        current_start = data[-1][6] + 1  # Next start is last kline close time + 1ms
        print(f"   📥 Collected {len(all_klines)} candles...")
        
        if len(data) < 1000:
            break
            
        time.sleep(0.1)  # Rate limiting safety
        
    df = pd.DataFrame(all_klines, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_asset_volume', 'number_of_trades',
        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
    ])
    
    # Standardize format for Flashback
    df['time'] = pd.to_datetime(df['timestamp'], unit='ms').dt.strftime('%Y-%m-%d %H:%M:%S')
    # Use exact columns required by Flashback
    final_df = df[['time', 'open', 'high', 'low', 'close', 'volume', 'timestamp']]
    
    output_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\flashback_data_today_15m.csv"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    final_df.to_csv(output_path, index=False)
    print(f"✅ Data saved to: {output_path}")
    print(f"📊 Total candles: {len(final_df)}")

if __name__ == "__main__":
    fetch_binance_data()
