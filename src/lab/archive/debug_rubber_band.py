
import json
import pandas as pd
import pandas_ta as ta
import numpy as np

def debug_strategy():
    # 1. Load Data
    path = r"D:\SovereignCanvas\arenaflows_v2_city\battle_data_dump.json"
    print(f"🔍 Loading: {path}")
    with open(path, 'r') as f:
        data = json.load(f)
        
    df = pd.DataFrame(data, columns=['time', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'q_vol', 'trades', 't_buy_base', 't_buy_quote', 'ignore'])
    # Convert to float
    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = df[col].astype(float)
        
    print(f"✅ Loaded {len(df)} candles.")
    
    # 2. Calculate Indicators (Same as Strategy)
    # BB (20, 2)
    bb = ta.bbands(df['close'], length=20, std=2.0)
    print(f"DEBUG: BB Columns: {bb.columns.tolist()}")
    df = pd.concat([df, bb], axis=1)
    
    # RSI (14)
    df['RSI'] = ta.rsi(df['close'], length=14)
    
    # ADX (14)
    adx = ta.adx(df['high'], df['low'], df['close'], length=14)
    df = pd.concat([df, adx], axis=1)
    
    # 3. Simulate Logic Loop
    print("\n🕵️‍♂️ INSPECTING SIGNALS (First 20 failures)...")
    
    hits = 0
    
    # Columns map: 
    # BBL_20_2.0, BBU_20_2.0, ADX_14
    
    for i in range(50, len(df)):
        row = df.iloc[i]
        
        # Conditions
        col_lower = [c for c in df.columns if c.startswith('BBL')][0]
        col_upper = [c for c in df.columns if c.startswith('BBU')][0]
        col_adx = [c for c in df.columns if c.startswith('ADX')][0]
        
        lower = df.iloc[i][col_lower]
        upper = df.iloc[i][col_upper]
        val_adx = df.iloc[i][col_adx]
        val_rsi = df.iloc[i]['RSI_14'] if 'RSI_14' in df.columns else df.iloc[i]['RSI']
        
        row = df.iloc[i]
        
        curr_low = row['low']
        curr_high = row['high']
        curr_price = row['close']
        
        # LOGIC CHECK (Matching Strategy V2)
        # Buy: Low < Band AND Close > Band (Rejection) logic? 
        # Strategy V2 Code: if (curr_low < lower) and (curr_price > lower):
        
        buy_signal = (curr_low < lower) and (curr_price > lower) and (val_rsi < 40) and (val_adx < 50)

        sell_signal = (curr_high >= upper) and (rsi_val > 60) and (adx_val < 50)
        
        if buy_signal or sell_signal:
            hits += 1
            action = "BUY" if buy_signal else "SELL"
            print(f"✅ MATCH FOUND at Index {i}: {action}")
            print(f"   Price: {row['close']} | BB Low/High: {lower:.2f}/{upper:.2f}")
            print(f"   RSI: {rsi_val:.1f} | ADX: {adx_val:.1f}")
            print("-" * 30)
            
    print(f"\n📊 TOTAL SIGNALS FOUND IN DATA: {hits}")
    
    if hits == 0:
        print("\n❌ NO SIGNALS FOUND! ANALYZING 'ALMOST' MATCHES...")
        # Check why?
        # Sample a few 'low' touches
        samples = df[df['low'] <= df['BBL_20_2.0']].head(5)
        print("\n-- Sample: Price Touched Lower Band --")
        for i, row in samples.iterrows():
            print(f"Index {i}: RSI={row['RSI']:.1f} (Req < 40), ADX={row['ADX_14']:.1f} (Req < 50)")

if __name__ == "__main__":
    debug_strategy()
