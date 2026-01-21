import ccxt
import pandas as pd
import time
from datetime import datetime
import os

def update_historical_data(symbol="BTC/USDT", timeframe="1m", file_path=r'D:\SovereignCanvas\arenaflows\data\parquet_db\BTCUSDT_1m_FULL.parquet'):
    print(f"📡 بدء تحديث البيانات لـ {symbol}...")
    
    # 1. تحميل البيانات القديمة وتحديد تاريخ الانتهاء
    df_old = pd.read_parquet(file_path)
    last_val = df_old['timestamp'].iloc[-1]
    
    # التعامل مع Timestamp أو رقم خام
    if isinstance(last_val, pd.Timestamp):
        last_ts_ms = int(last_val.timestamp() * 1000)
    elif last_val < 1e11: 
        last_ts_ms = int(last_val * 1000)
    else:
        last_ts_ms = int(last_val)
        
    print(f"🕒 آخر نقطة مسجلة: {pd.to_datetime(last_ts_ms, unit='ms')}")

    # 2. جلب البيانات الجديدة من Binance
    exchange = ccxt.binance()
    all_ohlcv = []
    since = last_ts_ms + 60000 # نبدأ من الدقيقة التالية
    
    limit = 1000
    while since < exchange.milliseconds():
        try:
            print(f"📥 جلب شموع من: {pd.to_datetime(since, unit='ms')}...")
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since, limit)
            if not ohlcv:
                break
            all_ohlcv.extend(ohlcv)
            since = ohlcv[-1][0] + 60000
            time.sleep(exchange.rateLimit / 1000)
        except Exception as e:
            print(f"⚠️ خطأ أثناء الجلب: {e}")
            break

    if not all_ohlcv:
        print("✅ البيانات محدثة بالفعل.")
        return

    # 3. دمج وحفظ البيانات
    df_new = pd.DataFrame(all_ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df_final = pd.concat([df_old, df_new]).drop_duplicates(subset=['timestamp']).reset_index(drop=True)
    
    df_final.to_parquet(file_path)
    print(f"📊 تم دمج {len(df_new)} شمعة جديدة. الإجمالي: {len(df_final)} شمعة.")
    print(f"🏁 انتهى التحديث حتى: {pd.to_datetime(df_final['timestamp'].iloc[-1], unit='ms')}")

if __name__ == "__main__":
    update_historical_data()
