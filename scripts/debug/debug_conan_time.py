import pandas as pd
import os
from datetime import datetime, timedelta

parquet_file = r"D:\SovereignCanvas\arenaflows_v2_city\data\parquet_db\BTCUSDT_1m.parquet"

print(f"🔍 Checking file: {parquet_file}")
if not os.path.exists(parquet_file):
    print("❌ File not found.")
else:
    try:
        df = pd.read_parquet(parquet_file)
        print(f"✅ Loaded {len(df)} candles.")
        print(f"📋 Columns: {df.columns.tolist()}")
        print("📝 Head:\n", df.head(2))
        
        # Check if 'timestamp' is in columns instead of index
        if 'timestamp' in df.columns:
            last_raw = df['timestamp'].max()
        elif 'time' in df.columns:
            last_raw = df['time'].max()
        else:
            last_raw = df.index.max()
        print(f"📍 Last Raw: {last_raw} (Type: {type(last_raw)})")
        
        # تحويل قطعي لـ datetime
        if isinstance(last_raw, (int, float)):
            unit = 'ms' if last_raw > 1e11 else 's'
            last_date = pd.to_datetime(last_raw, unit=unit)
        else:
            last_date = pd.to_datetime(last_raw)
        
        print(f"📅 Last Date (pandas): {last_date} (Type: {type(last_date)})")

        if hasattr(last_date, 'to_pydatetime'):
            last_date = last_date.to_pydatetime()
            print(f"📅 Last Date (python): {last_date} (Type: {type(last_date)})")
        
        if last_date.tzinfo is not None:
            last_date = last_date.replace(tzinfo=None)
            print(f"📅 Last Date (naive): {last_date}")

        now = datetime.now()
        print(f"🕒 Now: {now}")
        
        gap = now - last_date
        print(f"⏱️ Gap: {gap}")
        
    except Exception as e:
        print(f"❌ Error caught: {type(e).__name__}: {e}")
