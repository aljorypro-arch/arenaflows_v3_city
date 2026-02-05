
import pandas as pd
import sys
import os

# user path
SOURCE_CSV = r"D:\folderonmac\data\elliott_wave_with_backtesting\SovereignCourtCity\15m_BTCUSDT.csv"
TARGET_DIR = r"d:\SovereignCanvas\arenaflows_v2_city\data\parquet_db"
SYMBOL = "BTCUSDT"
INTERVAL = "15m"

def ingest():
    with open("ingest_log.txt", "w", encoding="utf-8") as log:
        def log_print(msg):
            print(msg)
            log.write(str(msg) + "\n")
            
        log_print(f"🚀 Ingesting: {SOURCE_CSV}")
        
        if not os.path.exists(SOURCE_CSV):
            log_print("❌ User CSV not found!")
            return
            
        try:
            df = pd.read_csv(SOURCE_CSV)
            log_print(f"   Original Columns: {list(df.columns)}")
            
            # Normalize columns
            col_map = {c: c.lower().strip() for c in df.columns}
            df.rename(columns=col_map, inplace=True)
            
            if 'time' in df.columns and 'timestamp' not in df.columns:
                df.rename(columns={'time': 'timestamp'}, inplace=True)
                
            # Keep only required columns
            required = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
            missing = [c for c in required if c not in df.columns]
            
            if missing:
                log_print(f"❌ Missing columns: {missing}")
                return

            # Filter columns strictly
            df = df[required].copy()
            
            # Ensure numeric types
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            df.dropna(inplace=True)
                
            if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                
            df.set_index('timestamp', inplace=True)
            df.sort_index(inplace=True)
            
            if not os.path.exists(TARGET_DIR):
                os.makedirs(TARGET_DIR)
                
            target_file = os.path.join(TARGET_DIR, f"{SYMBOL}_{INTERVAL}.parquet")
            df.to_parquet(target_file)
            
            log_print(f"✅ Saved to: {target_file}")
            log_print(f"   Rows: {len(df)}")
            log_print(f"   Range: {df.index.min()} -> {df.index.max()}")
            
        except Exception as e:
            log_print(f"❌ Error: {e}")

if __name__ == "__main__":
    ingest()
