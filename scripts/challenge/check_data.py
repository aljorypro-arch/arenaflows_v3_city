
import sys
import os
from datetime import datetime
import pandas as pd

# إضافة المسار الجذري للمشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.data.data_vault import DataVault

def check_period(vault, symbol, start_str, end_str, interval="15m"):
    print(f"\n🔍 Checking Period: {start_str} -> {end_str} ({interval})")
    start_dt = datetime.strptime(start_str, "%Y-%m-%d")
    end_dt = datetime.strptime(end_str, "%Y-%m-%d")
    
    try:
        # نحمل البيانات الخام (1m) ثم نجمعها للتأكد
        df = vault.get_data(symbol, timeframe=interval, start_date=start_dt, end_date=end_dt)
        
        if df.empty:
            print("❌ MISSING: No data found for this period.")
            return False
            
        real_start = df.index.min()
        real_end = df.index.max()
        
        print(f"✅ FOUND: {len(df)} candles.")
        print(f"   Real Range: {real_start} -> {real_end}")
        
        # تحقق تقريبي (قد يكون هناك نقص بضعة أيام في البداية والنهاية بسبب التداول)
        if real_start > start_dt:
             print(f"⚠️ WARNING: Data starts late ({real_start})")
        if real_end < end_dt:
             print(f"⚠️ WARNING: Data ends early ({real_end})")
             
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def main():
    vault = DataVault()
    symbol = "BTCUSDT"
    
    print("⚔️ SOVEREIGN CHALLENGE DATA CHECK ⚔️")
    print(f"Symbol: {symbol}")
    
    # 1. Panic Mode (Crash)
    # 2020-03-07 -> 2020-03-23
    print("\n[🟥 ROUND 1: PANIC MODE]")
    check_period(vault, symbol, "2020-03-07", "2020-03-23")
    
    # 2. Chop Hell (Sideways)
    # 2024-04-01 -> 2024-06-30
    print("\n[🟨 ROUND 2: CHOP HELL]")
    check_period(vault, symbol, "2024-04-01", "2024-06-30")
    
    # 3. Trend Heaven (Bull Run)
    # 2020-10-01 -> 2021-02-15
    print("\n[🟩 ROUND 3: TREND HEAVEN]")
    check_period(vault, symbol, "2020-10-01", "2021-02-15")

if __name__ == "__main__":
    main()
