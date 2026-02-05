
import json
import pandas as pd
import numpy as np
import os

def analyze_dump():
    path = r"D:\SovereignCanvas\arenaflows_v2_city\battle_data_dump.json"
    
    if not os.path.exists(path):
        print(f"❌ File not found: {path}")
        return

    print(f"🔍 Analyzing: {path}")
    
    with open(path, 'r') as f:
        data = json.load(f)
        
    # Columns: [Open Time, Open, High, Low, Close, Volume, ...]
    df = pd.DataFrame(data, columns=['time', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'q_vol', 'trades', 't_buy_base', 't_buy_quote', 'ignore'])
    
    # Convert types
    df['open'] = df['open'].astype(float)
    df['high'] = df['high'].astype(float)
    df['low'] = df['low'].astype(float)
    df['close'] = df['close'].astype(float)
    df['volume'] = df['volume'].astype(float)
    
    # --- Metrics ---
    start_price = df['open'].iloc[0]
    end_price = df['close'].iloc[-1]
    price_change = ((end_price - start_price) / start_price) * 100
    
    high_max = df['high'].max()
    low_min = df['low'].min()
    range_pct = ((high_max - low_min) / low_min) * 100
    
    # Volatility (Average Candle Range %)
    df['candle_range_pct'] = ((df['high'] - df['low']) / df['open']) * 100
    avg_volatility = df['candle_range_pct'].mean()
    
    # Directionality (Green vs Red)
    df['color'] = np.where(df['close'] > df['open'], 'GREEN', 'RED')
    green_count = len(df[df['color'] == 'GREEN'])
    red_count = len(df[df['color'] == 'RED'])
    
    print("\n" + "="*40)
    print("📊 MARKET BIOPSY (10 Days Context)")
    print("="*40)
    print(f"🔹 Candles: {len(df)}")
    print(f"🔹 Start Price: ${start_price:.2f}")
    print(f"🔹 End Price:   ${end_price:.2f}")
    print(f"🔹 Net Change:  {price_change:+.2f}%")
    print(f"🔹 Total Range: {range_pct:.2f}% (High: {high_max} / Low: {low_min})")
    print("-" * 30)
    print(f"🔹 Avg Volatility (Candle Size): {avg_volatility:.2f}%")
    print(f"🔹 Green Candles: {green_count}")
    print(f"🔹 Red Candles:   {red_count}")
    print("-" * 30)
    
    # Simple Chop Detection
    # If the net change is small compared to the total path traveled (efficiency)
    total_path = df['candle_range_pct'].sum() # Proxy for total distance
    efficiency = abs(price_change) / total_path if total_path > 0 else 0
    
    state = "UNKNOWN"
    if efficiency < 0.1: state = "🦀 CHOPPY / RANGING (Very Low Efficiency)"
    elif efficiency < 0.3: state = "🌊 MIXED / VOLATILE"
    else: state = "🚀 TRENDING"
    
    print(f"🧠 MARKET STATE DIAGNOSIS: {state}")
    print(f"   (Efficiency Factor: {efficiency:.4f})")
    print("="*40)

if __name__ == "__main__":
    analyze_dump()
