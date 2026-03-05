import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging

# إضافة المسار الجذري للنظام
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data.data_vault import DataVault
from src.libraries.indicators.swingmacd.swingmacd_v13 import SwingMACD_v13

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("Sovereign_Gate_Tester")

CACHE_DIR = os.path.join(project_root, "data", "validity_test", "cache")

# ==============================================================================
# 👑 SOVEREIGN GATE DEFINITION (تعديل الشروط هنا)
# ==============================================================================
def sovereign_gate(v4_data, v13_live):
    """
    هنا تكتب منطق "البوابة" الخاص بك.
    v4_data (Dict): يحتوي على (state, strength, confidence, bias, trend, retracement, etc.)
    v13_live (Dict): يحتوي على مخرجات v13 للحظة الدخول (macd, signal, histogram, swing_type)
    
    Return: True لتفعيل الدخول، False للتجاهل.
    """
    
    # مثال لشرط دخول سيادي ومعقد:
    # 1. الحالة الهيكلية هي ZIGZAG_BULL
    condition_1 = v4_data['state'] == "ZIGZAG_BULL"
    
    # 2. القوة الهيكلية أكبر من 0.5 (اختياري)
    condition_2 = v4_data['strength'] > 0.3
    
    # 3. توقيت الدخول بـ v13: تحول الهيستوجرام للموجب
    condition_3 = v13_live['histogram'] > 0
    
    if condition_1 and condition_2 and condition_3:
        return True
        
    return False
# ==============================================================================

def run_gate_test(symbol="BTCUSDT", gate_name="Custom_Gate"):
    """
    يقرأ من الكاش ويطبق البوابة السيادية مع تتبع 48 ساعة
    """
    cache_path = os.path.join(CACHE_DIR, f"v4_signals_{symbol}.npy")
    if not os.path.exists(cache_path):
        logger.error("❌ ملف الكاش غير موجود. يرجى تشغيل verify_v4_truth.py أولاً لبناء الكاش.")
        return

    cache_data = np.load(cache_path, allow_pickle=True)
    
    vault = DataVault()
    info = vault.get_data_info(symbol)
    df_1m = vault.get_data(symbol, "1m", start_date=cache_data[0]['timestamp'], end_date=info['end_date'])

    engine_v13 = SwingMACD_v13()
    results = []
    cooldown_until = None
    
    TRACKING_MINUTES = 2880 # 48 ساعة

    logger.info(f"⏳ بدء اختبار البوابة [{gate_name}] على الكاش...")

    for signal in cache_data:
        current_time_15m = signal['timestamp']
        
        if cooldown_until and current_time_15m < cooldown_until:
            continue
            
        # --- البحث عن نقطة الدخول (Trigger) عبر البوابة السيادية ---
        entry_search_start = current_time_15m + timedelta(minutes=1)
        entry_search_end = current_time_15m + timedelta(minutes=15)
        
        minute_data_slice = df_1m[(df_1m.index >= entry_search_start) & (df_1m.index <= entry_search_end)]
        
        entry_found = False
        entry_time = None
        entry_price = None
        
        for m_idx in range(len(minute_data_slice)):
            m_time = minute_data_slice.index[m_idx]
            v13_history = df_1m[(df_1m.index < m_time)].tail(100)
            v13_history = pd.concat([v13_history, minute_data_slice.iloc[[m_idx]]])
            
            v13_res = engine_v13.calculate(v13_history)
            if not v13_res: continue
            
            curr_v13 = v13_res[-1]
            
            # 🕊️ استدعاء البوابة السيادية
            if sovereign_gate(signal, curr_v13):
                entry_found = True
                entry_time = m_time
                entry_price = minute_data_slice.iloc[m_idx]['close']
                break
        
        if entry_found:
            # --- تتبع 48 ساعة ---
            tracking_end = entry_time + timedelta(hours=48)
            tracking_df = df_1m[(df_1m.index > entry_time) & (df_1m.index <= tracking_end)]
            
            if not tracking_df.empty:
                prices = tracking_df['close'].tolist()
                if len(prices) < TRACKING_MINUTES:
                    prices += [prices[-1]] * (TRACKING_MINUTES - len(prices))
                    
                results.append({
                    "signal_time": str(current_time_15m),
                    "entry_time": str(entry_time),
                    "entry_price": float(entry_price),
                    "price_curve": prices[:TRACKING_MINUTES]
                })
                
                cooldown_until = entry_time + timedelta(hours=4)
                logger.info(f"✅ بوابة [{gate_name}] فتحت عند {entry_time} | الربح المتوقع للفترة: {((prices[-1]-entry_price)/entry_price*100):.2f}%")

    # حفظ النتائج وتحديث التقرير
    output_dir = os.path.join(project_root, "data", "validity_test")
    filename = f"v4_truth_CUSTOM_{gate_name}.json"
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)
        
    logger.info(f"💾 تم حفظ {len(results)} صفقة في: {filepath}")
    
    # ملاحظة سيادية: يجب تشغيل visualize_v4_truth.py بعد هذا لمشاهدة الرسم البياني المحدث.
    return filepath

if __name__ == "__main__":
    run_gate_test(gate_name="SOVEREIGN_GATE")
