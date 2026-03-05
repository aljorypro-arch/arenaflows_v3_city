import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

# إضافة المسار الجذري للنظام
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data.data_vault import DataVault
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("Uranus_Cache_Generator")

CACHE_DIR = os.path.join(project_root, "data", "validity_test", "cache")
os.makedirs(CACHE_DIR, exist_ok=True)

def cache_uranus_signals(symbol="BTCUSDT", days=14):
    """
    استخراج مخرجات Uranus V2 (BOS, MSS, Zones) وحفظها في كاش NumPy.
    """
    vault = DataVault()
    try:
        info = vault.get_data_info(symbol)
        end_date = info['end_date']
        start_date = end_date - timedelta(days=days)
    except:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

    logger.info(f"💎 بدء استخراج كنوز أورانوس (Uranus Caching): {start_date} -> {end_date}")
    df_15m = vault.get_data(symbol, "15m", start_date=start_date, end_date=end_date)
    
    if df_15m.empty:
        logger.error("❌ فشل تحميل بيانات 15m لأورانوس")
        return None

    engine = UranusLibrary()
    cache_data = []

    # معالجة الشموع واستخراج الأحداث والمناطق
    for i in range(len(df_15m)):
        new_findings = engine.process_candle(df_15m, i)
        
        # تسجيل الحالة الحالية لكل شمعة لتسهيل الربط
        cache_data.append({
            "timestamp": df_15m.index[i],
            "trend": engine.trend.value,
            "events": [vars(e) for e in engine.events if e.index == i],
            "active_zones": [vars(z) for z in engine.active_zones if not z.mitigated],
            "close": df_15m.iloc[i]['close']
        })

    cache_path = os.path.join(CACHE_DIR, f"uranus_signals_{symbol}.npy")
    np.save(cache_path, cache_data)
    logger.info(f"✅ تم حفظ كاش أورانوس لـ {len(cache_data)} شمعة في: {cache_path}")
    return cache_path

if __name__ == "__main__":
    cache_uranus_signals()
