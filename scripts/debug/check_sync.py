
import sqlite3
import pandas as pd
import os
from datetime import datetime

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"
parquet_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\parquet_db\BTCUSDT_15m.parquet"

def check_sync():
    print(f"\n{'='*60}")
    print(f"🕵️‍♂️ SYSTEM SYNC CHECK")
    print(f"{'='*60}")

    # 1. Check DB
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT timestamp FROM sessions ORDER BY timestamp DESC LIMIT 1;")
        last_db = cursor.fetchone()
        conn.close()
        print(f"⚖️ Court DB Last Entry:    {last_db[0] if last_db else 'Empty'}")
    else:
        print("❌ Court DB Not Found.")

    # 2. Check Parquet
    if os.path.exists(parquet_path):
        df = pd.read_parquet(parquet_path)
        if 'timestamp' in df.columns:
            last_pq = df['timestamp'].max()
        else:
            last_pq = df.index.max()
        print(f"🕯️ Parquet DB Last Entry:  {last_pq}")
    else:
        print("❌ Parquet File Not Found.")
    
    print(f"{'='*60}\n")

if __name__ == "__main__":
    check_sync()
