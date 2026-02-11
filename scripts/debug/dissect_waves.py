import pandas as pd
import numpy as np
import requests
from datetime import datetime
import sys
import os

# إضافة المسارات اللازمة للاستيراد
sys.path.append(os.path.abspath(os.path.join(os.getcwd())))
from src.libraries.indicators.swingmacd.swingmacd_v16 import SwingMACD_v16_Internal, BaseWaveIndicator

def fetch_binance_candles(symbol='BTCUSDT', interval='15m', limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    response = requests.get(url)
    data = response.json()
    
    df = pd.DataFrame(data, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_asset_volume', 'number_of_trades',
        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
    ])
    
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df['close'] = df['close'].astype(float)
    df['high'] = df['high'].astype(float)
    df['low'] = df['low'].astype(float)
    df['open'] = df['open'].astype(float)
    df['volume'] = df['volume'].astype(float)
    
    return df

def audit_waves():
    print("⚖️ Starting Wave Dissection Protocol...")
    
    # 1. Fetch Data
    df = fetch_binance_candles()
    df.set_index('timestamp', inplace=True) # ضروري لجلب التواريخ
    print(f"📊 Fetched {len(df)} candles from Binance.")
    
    # 2. Run Engine
    engine = SwingMACD_v16_Internal()
    processed_df = engine.calculate(df)
    
    # 3. Extract Swings (The hidden logic)
    indicator = engine.base_indicator
    df_with_swings = indicator._detect_swings(processed_df)
    swings = indicator._extract_swings(df_with_swings)
    
    print(f"\n🌊 [WAVE REPORT]")
    print(f"Total Swings Detected: {len(swings)}")
    
    for i, s in enumerate(swings):
        label = f"Point {i}"
        if i == 0: label = "Wave 0 (Start)"
        elif i == 1: label = "Wave 1 End"
        elif i == 2: label = "Wave 2 End"
        elif i == 3: label = "Wave 3 End"
        elif i == 4: label = "Wave 4 End"
        elif i == 5: label = "Wave 5 End"
        
        # s['time'] will now be the timestamp if index is timestamp
        actual_time = s['time']
        ts_str = actual_time.strftime('%Y-%m-%d %H:%M')
        print(f"📍 {label}: {ts_str} | Price: {s['price_at_swing']:.2f} | Hist: {s.get('hist_at_swing', 0):.4f} | Type: {s['type']}")

    last_wave = processed_df['ew_current_wave'].iloc[-1]
    confidence = processed_df['ew_confidence'].iloc[-1]
    print(f"\n⚖️ FINAL VERDICT: {last_wave} (Conf: {confidence}%)")

if __name__ == "__main__":
    audit_waves()
