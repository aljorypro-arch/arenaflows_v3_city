import pandas as pd
import json
import os

def analyze():
    # Paths
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    log_path = os.path.join(project_root, "logs", "flashback_cognition.log")
    data_path = os.path.join(project_root, "data", "flashback_data_15m.csv")
    
    # 1. Load Data
    print("Loading historical data...")
    df_data = pd.read_csv(data_path)
    if 'time' in df_data.columns:
        df_data['time_dt'] = pd.to_datetime(df_data['time'])
    
    # 2. Load Logs
    print("Loading cognition logs...")
    logs = []
    with open(log_path, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                logs.append(json.loads(line))
            except:
                pass
                
    df_logs = pd.DataFrame(logs)
    df_logs['timestamp_dt'] = pd.to_datetime(df_logs['timestamp'])
    
    # 3. Find specific target
    target_price = 69205.05
    tolerance = 10.0 # $10 tolerance
    
    print(f"\n--- Searching for logs around close_candle: {target_price} ---")
    
    matches = df_logs[abs(df_logs['close_candle'] - target_price) < tolerance]
    
    if matches.empty:
        print("No exact matches found. Looking for closest prices...")
        matches = df_logs.iloc[(df_logs['close_candle'] - target_price).abs().argsort()[:5]]
        
    for _, row in matches.iterrows():
        print(f"\nMatch Found:")
        print(f"Timestamp Log: {row['timestamp']}")
        print(f"Price: {row['close_candle']}")
        print(f"State: {row['state']}")
        
        # Find context in historical data
        idx_match = df_data.index[df_data['time_dt'] <= row['timestamp_dt']].max()
        if pd.isna(idx_match):
            continue
            
        print("\nHistorical Context (Previous 10 candles):")
        start_idx = max(0, idx_match - 10)
        context_df = df_data.iloc[start_idx:idx_match+1]
        
        for i, ctx_row in context_df.iterrows():
            marker = "--> " if i == idx_match else "    "
            print(f"{marker}{ctx_row['time']} | O: {ctx_row['open']:.2f} | H: {ctx_row['high']:.2f} | L: {ctx_row['low']:.2f} | C: {ctx_row['close']:.2f} | V: {ctx_row['volume']:.2f}")

if __name__ == "__main__":
    analyze()
