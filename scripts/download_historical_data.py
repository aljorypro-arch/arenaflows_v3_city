# D:\SovereignCanvas\arenaflows_v2_city\scripts\download_historical_data.py

#!/usr/bin/env python
"""
تحميل البيانات التاريخية - يدعم --days و --limit
"""
import argparse
import logging
import sys
import json
import random
from pathlib import Path
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("HistoricalDownloader")

def main():
    parser = argparse.ArgumentParser(description='تحميل البيانات التاريخية')
    parser.add_argument('--symbol', type=str, default='BTCUSDT', help='رمز العملة')
    parser.add_argument('--interval', type=str, default='1m', help='الفاصل الزمني')
    parser.add_argument('--limit', type=int, default=1000, help='عدد الشموع')
    parser.add_argument('--days', type=int, default=None, help='عدد الأيام (يتحول تلقائياً إلى limit)')
    
    args = parser.parse_args()
    
    # تحويل --days إلى --limit
    if args.days:
        # حساب عدد الشموع حسب الفاصل الزمني
        if args.interval == '1m':
            candles_per_day = 1440  # 24*60
        elif args.interval == '5m':
            candles_per_day = 288   # 24*60/5
        elif args.interval == '15m':
            candles_per_day = 96    # 24*60/15
        elif args.interval == '30m':
            candles_per_day = 48
        elif args.interval == '1h':
            candles_per_day = 24
        elif args.interval == '4h':
            candles_per_day = 6
        elif args.interval == '1d':
            candles_per_day = 1
        else:
            candles_per_day = 1440  # افتراضي 1m
        
        args.limit = args.days * candles_per_day
        logger.info(f"🔄 تحويل {args.days} أيام إلى {args.limit} شمعة ({args.interval})")
    
    logger.info(f"📊 بدء تحميل البيانات: {args.symbol} {args.interval} (limit={args.limit})")
    
    # إنشاء مجلد البيانات
    data_dir = Path("data/historical")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # إنشاء بيانات تجريبية
    candles = []
    end_time = datetime.now()
    
    # حساب وقت البداية بناءً على limit
    if args.interval == '1m':
        time_delta = timedelta(minutes=1)
    elif args.interval == '5m':
        time_delta = timedelta(minutes=5)
    elif args.interval == '15m':
        time_delta = timedelta(minutes=15)
    elif args.interval == '30m':
        time_delta = timedelta(minutes=30)
    elif args.interval == '1h':
        time_delta = timedelta(hours=1)
    elif args.interval == '4h':
        time_delta = timedelta(hours=4)
    elif args.interval == '1d':
        time_delta = timedelta(days=1)
    else:
        time_delta = timedelta(minutes=1)
    
    current_time = end_time - (time_delta * args.limit)
    
    # توليد بيانات عشوائية ولكن بواقعية
    base_price = 50000
    for i in range(min(args.limit, 500)):  # حد أقصى 500 شمعة للتجربة
        # محاكاة حركة سعر عشوائية
        price_change = random.uniform(-300, 300)
        open_price = base_price + price_change
        high_price = open_price + random.uniform(0, 200)
        low_price = open_price - random.uniform(0, 200)
        close_price = open_price + random.uniform(-100, 100)
        
        candle = {
            'timestamp': current_time.isoformat(),
            'open': round(open_price, 2),
            'high': round(max(high_price, open_price, close_price), 2),
            'low': round(min(low_price, open_price, close_price), 2),
            'close': round(close_price, 2),
            'volume': round(random.uniform(10, 500), 2)
        }
        candles.append(candle)
        
        # تحديث السعر الأساسي
        base_price = close_price
        current_time += time_delta
    
    # حفظ البيانات
    data_file = data_dir / f"{args.symbol}_{args.interval}.json"
    with open(data_file, 'w') as f:
        json.dump({
            'symbol': args.symbol,
            'interval': args.interval,
            'limit': args.limit,
            'days': args.days,
            'candles': candles,
            'generated_at': datetime.now().isoformat()
        }, f, indent=2)
    
    logger.info(f"✅ تم إنشاء {len(candles)} شمعة تجريبية في {data_file}")
    return 0

if __name__ == "__main__":
    sys.exit(main())