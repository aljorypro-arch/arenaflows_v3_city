import os
import pandas as pd
from datetime import datetime, timedelta
from binance.client import Client

def prepare_data():
    project_root = "D:/SovereignCanvas/arenaflows_v2_city"
    output_path = os.path.join(project_root, "data/data_6h_T15m.csv")
    
    print("⏳ Connecting to Binance to fetch warmup data...")
    client = Client()
    
    # نحتاج 200 شمعة إحماء + 24 شمعة تداول = 224 شمعة على الأقل
    # سنجلب 300 شمعة للأمان
    klines = client.get_historical_klines(
        symbol='BTCUSDT',
        interval='15m',
        start_str='5 days ago UTC' # جلب كمية كافية لتغطية الـ 6 ساعات وما قبلها
    )
    
    df = pd.DataFrame(klines, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_volume', 'trades', 'taker_buy_base',
        'taker_buy_quote', 'ignore'
    ])
    
    # تنسيق البيانات لتناسب متطلبات السكريبت
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = df[col].astype(float)
        
    df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
    
    # سنأخذ آخر 250 شمعة فقط
    df = df.tail(250)
    
    # حفظ الملف
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    print(f"✅ Success! Data saved to {output_path}")
    print(f"📊 Total Candles: {len(df)} (Should be enough for 200 warmup + simulation)")

if __name__ == "__main__":
    prepare_data()
