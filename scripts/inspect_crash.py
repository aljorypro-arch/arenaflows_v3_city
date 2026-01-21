import pandas as pd
import pandas_ta as ta
from datetime import datetime
import os

def inspect_crash():
    parquet_path = r"data/parquet_db/BTCUSDT_1m.parquet"
    df = pd.read_parquet(parquet_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df.set_index('timestamp', inplace=True)

    # Calculate Indicators matching the Strategy
    # 1. EMAs
    df['ema_fast'] = ta.ema(df['close'], length=16)
    df['ema_slow'] = ta.ema(df['close'], length=33)
    
    # 2. RSI
    df['rsi'] = ta.rsi(df['close'], length=14)
    
    # 3. Heiken Ashi
    df_ha = df.copy()
    df_ha['ha_close'] = (df_ha['open'] + df_ha['high'] + df_ha['low'] + df_ha['close']) / 4
    # Approximate HA Open provided in strategy
    df_ha['ha_open'] = (df_ha['open'].shift(1) + df_ha['close'].shift(1)) / 2
    
    df['ha_green'] = df_ha['ha_close'] > df_ha['ha_open']
    df['ha_red'] = df_ha['ha_close'] < df_ha['ha_open']

    # 4. Conditions
    df['death_cross'] = df['ema_fast'] < df['ema_slow']
    df['rsi_safe_sell'] = df['rsi'] > 29  # Must be TRUE to sell

    # Focus on the crash time: 2026-01-21 16:00
    target_time = pd.Timestamp("2026-01-21 16:00:00")
    
    # Look at a window around it (15:30 to 16:30)
    start_window = target_time - pd.Timedelta(minutes=60)
    end_window = target_time + pd.Timedelta(minutes=30)
    
    subset = df.loc[start_window:end_window].copy()
    
    print("="*60)
    print(f"🕵️ FORENSIC ANALYSIS: Why did Titan miss the crash at {target_time}?")
    print("="*60)
    
    # Check the specific crash minute (approximate start of the hourly candle)
    # Since resampling showed 16:00 is the candle, the drop happened 16:00-17:00
    # Let's verify the minute-by-minute triggers
    
    # Filter for minutes where HA is RED (Selling opportunity)
    potential_sells = subset[subset['ha_red'] == True]
    
    print(f"\n🔍 Checking conditions during the drop window ({start_window.time()} - {end_window.time()}):\n")
    print(f"{'Time':<20} | {'Price':<8} | {'DeathCross?':<12} | {'RSI':<6} | {'Safe?':<6} | {'HA Red?':<8} | {'TRIGGER?'}")
    print("-" * 90)
    
    for t, row in subset.iterrows():
        # Only print every 5 mins or if meaningful change
        if t.minute % 5 != 0: continue
            
        price = row['close']
        dc = "✅ YES" if row['death_cross'] else "❌ NO"
        rsi = row['rsi']
        safe = "✅ YES" if row['rsi_safe_sell'] else "⛔ BLOCK" # RSI > 29
        ha = "🟥 RED" if row['ha_red'] else "🟩 GREEN"
        
        trigger = "❌"
        if row['death_cross'] and row['rsi_safe_sell'] and row['ha_red']:
            trigger = "🔥 FIRE!"
        
        print(f"{t.strftime('%H:%M'):<20} | {price:<8.0f} | {dc:<12} | {rsi:<6.1f} | {safe:<6} | {ha:<8} | {trigger}")

if __name__ == "__main__":
    inspect_crash()
