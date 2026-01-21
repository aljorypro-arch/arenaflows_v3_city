import pandas as pd
import pandas_ta as ta
from datetime import datetime
import os

def inspect_all_strategies(target_time_str="2026-01-21 16:00:00"):
    parquet_path = r"data/parquet_db/BTCUSDT_1m.parquet"
    if not os.path.exists(parquet_path):
        print("Data file not found.")
        return

    df = pd.read_parquet(parquet_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df.set_index('timestamp', inplace=True)

    # --- INDICATORS SETUP ---
    # 1. Titan Indicators
    df['ema_fast'] = ta.ema(df['close'], length=16)
    df['ema_slow'] = ta.ema(df['close'], length=33)
    df['rsi'] = ta.rsi(df['close'], length=14)
    # Heiken Ashi
    df_ha = df.copy()
    df_ha['ha_close'] = (df_ha['open'] + df_ha['high'] + df_ha['low'] + df_ha['close']) / 4
    df_ha['ha_open'] = (df_ha['open'].shift(1) + df_ha['close'].shift(1)) / 2
    df['ha_green'] = df_ha['ha_close'] > df_ha['ha_open']
    df['ha_red'] = df_ha['ha_close'] < df_ha['ha_open']
    
    # 2. WhaleHunter Indicators (Volume & Bias)
    df['vol_ma'] = ta.sma(df['volume'], length=20)
    df['vol_breakout'] = df['volume'] > (df['vol_ma'] * 1.5) # Using 1.5x filter
    
    target_time = pd.Timestamp(target_time_str)
    start_window = target_time - pd.Timedelta(minutes=30)
    end_window = target_time + pd.Timedelta(minutes=30)
    
    subset = df.loc[start_window:end_window].copy()
    
    print("="*80)
    print(f"🕵️  STRATEGY AUTOPSY REPORT: Why did they miss 16:00?")
    print("="*80)
    
    print(f"\n1. SOVEREIGN TITAN (Optimized)")
    print(f"{'Time':<10} | {'Price':<8} | {'Cross?':<8} | {'RSI':<5} | {'HA':<6} | {'Trigger?'}")
    print("-" * 60)
    for t, row in subset.iterrows():
        if t.minute % 5 != 0: continue
        dc = "✅" if row['ema_fast'] < row['ema_slow'] else "❌"
        rsi_ok = "✅" if row['rsi'] > 29 else "⛔"
        ha = "🟥" if row['ha_red'] else "🟩"
        trigger = "❌"
        # Old Logic: Cross + RSI + HA
        if row['ema_fast'] < row['ema_slow'] and row['rsi'] > 29 and row['ha_red']:
            trigger = "🔥"
        print(f"{t.strftime('%H:%M'):<10} | {row['close']:<8.0f} | {dc:<8} | {row['rsi']:<5.1f} {rsi_ok} | {ha:<6} | {trigger}")

    print(f"\n2. WHALE HUNTER (Volume Only)")
    print(f"{'Time':<10} | {'Vol':<8} | {'AvgVol':<8} | {'Spike?':<8} | {'Trigger?'}")
    print("-" * 60)
    for t, row in subset.iterrows():
        if t.minute % 5 != 0: continue
        spike = "✅" if row['vol_breakout'] else "❌"
        # Logic: Vol Spike
        trigger = "🔥" if row['vol_breakout'] else "❌"
        print(f"{t.strftime('%H:%M'):<10} | {row['volume']:<8.0f} | {row['vol_ma']:<8.0f} | {spike:<8} | {trigger}")

    print("\n🧐 DIAGNOSIS:")
    print("   - TITAN missed because EMA Cross (Death Cross) LAGS behind the drop.")
    print("   - WHALE HUNTER likely saw volume spikes, but was blocked by Court/Cooldown or Bias?")
    
if __name__ == "__main__":
    inspect_all_strategies()
