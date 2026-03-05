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
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.libraries.indicators.swingmacd.swingmacd_v13 import SwingMACD_v13

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("V4_Truth_Tester")

CACHE_DIR = os.path.join(project_root, "data", "validity_test", "cache")
os.makedirs(CACHE_DIR, exist_ok=True)

def cache_v4_signals(symbol="BTCUSDT", days=14):
    """
    يقوم بحساب مخرجات V4 لفترة زمنية وحفظها في كاش NumPy
    للسماح بتغيير شروط الدخول دون إعادة حساب المؤشر الثقيل.
    """
    vault = DataVault()
    try:
        info = vault.get_data_info(symbol)
        end_date = info['end_date']
        start_date = end_date - timedelta(days=days)
    except:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

    logger.info(f"💾 بدء عملية تخزين المؤشر (Caching) للفترة: {start_date} -> {end_date}")
    df_15m = vault.get_data(symbol, "15m", start_date=start_date, end_date=end_date)
    
    if df_15m.empty:
        logger.error("❌ فشل تحميل بيانات 15m")
        return None

    engine_v4 = SwingMACD_Sovereign_V4()
    cache_data = []

    for i in range(50, len(df_15m)):
        current_time = df_15m.index[i]
        history_df = df_15m.iloc[max(0, i-200):i+1].copy()
        output = engine_v4.calculate(history_df, output_format='dataclass')
        
        ctx = output.get('market_context')
        if ctx:
            cache_data.append({
                "timestamp": current_time,
                "close": df_15m.iloc[i]['close'],
                "state": ctx.state,
                "trend": ctx.trend,
                "bias": ctx.bias,
                "confidence": ctx.confidence,
                "strength": getattr(ctx, 'structure_strength', 0),
                "retracement": getattr(ctx, 'retracement_ratio', 0),
                "fatigue": getattr(ctx, 'fatigue_index', 0),
                "efficiency": getattr(ctx, 'efficiency_score', 0),
                "is_50_safe": output.get('is_50_barrier_safe', False)
            })

    cache_path = os.path.join(CACHE_DIR, f"v4_signals_{symbol}.npy")
    np.save(cache_path, cache_data)
    logger.info(f"✅ تم حفظ الكاش الذكي لـ {len(cache_data)} شمعة في: {cache_path}")
    return cache_path

def run_validity_test_from_cache(target_state="ZIGZAG_BULL", trigger_mode="A", symbol="BTCUSDT"):
    """
    يقرأ من الكاش ويطبق المحفزات مع تتبع 24 ساعة
    """
    cache_path = os.path.join(CACHE_DIR, f"v4_signals_{symbol}.npy")
    if not os.path.exists(cache_path):
        logger.error("❌ ملف الكاش غير موجود. يرجى تشغيل عملية التخزين أولاً.")
        return

    cache_data = np.load(cache_path, allow_pickle=True)
    
    vault = DataVault()
    # نحتاج بيانات الدقيقة للترغرات والتتبع (24 ساعة)
    # نسحب نطاق أوسع قليلاً لضمان توفر بيانات التتبع لآخر صفقة
    info = vault.get_data_info(symbol)
    df_1m = vault.get_data(symbol, "1m", start_date=cache_data[0]['timestamp'], end_date=info['end_date'])

    engine_v13 = SwingMACD_v13()
    results = []
    cooldown_until = None
    
    # نافذة تتبع 48 ساعة (2880 دقيقة)
    TRACKING_MINUTES = 2880 

    for signal in cache_data:
        current_time_15m = signal['timestamp']
        market_state = signal['state']
        
        if cooldown_until and current_time_15m < cooldown_until:
            continue
            
        if market_state == target_state:
            # --- البحث عن نقطة الدخول (Trigger) ---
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
                prev_v13 = v13_res[-2] if len(v13_res) > 1 else None
                
                if trigger_mode == "A": entry_found = True
                elif trigger_mode == "B":
                    if prev_v13 and prev_v13['histogram'] <= 0 and curr_v13['histogram'] > 0: entry_found = True
                elif trigger_mode == "C":
                    if curr_v13['swing_type'] == "High Swing": entry_found = True
                elif trigger_mode == "D":
                    if prev_v13 and prev_v13['macd'] <= prev_v13['signal'] and curr_v13['macd'] > curr_v13['signal']: entry_found = True
                        
                if entry_found:
                    entry_time = m_time
                    entry_price = minute_data_slice.iloc[m_idx]['close']
                    break
            
            if entry_found:
                # --- تتبع 24 ساعة ---
                tracking_end = entry_time + timedelta(hours=24)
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
                    logger.info(f"✅ صفقة [{trigger_mode}] عند {entry_time} | تتبع 24 ساعة مفعل")

    # حفظ النتائج النهائية
    output_dir = os.path.join(project_root, "data", "validity_test")
    filename = f"v4_truth_{target_state}_{trigger_mode}.json"
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)
        
    logger.info(f"💾 تم حفظ {len(results)} صفقة (تتبع 24س) في: {filepath}")

if __name__ == "__main__":
    # 1. تحديث الكاش أولاً (مرة واحدة)
    cache_v4_signals()
    
# --- ميكانيكية الفصل السيادي (Brain-Decision Decoupling) ---
def run_gate_refresh(gate_name="Fast_Iteration"):
    """
    هذا هو مفتاح 'القرار السريع'. لا يحسب المؤشر، فقط يقرأ الكنز (الكاش)
    ويصدر النتائج في ثوانٍ.
    """
    run_validity_test_from_cache(target_state="ZIGZAG_BULL", trigger_mode="A", symbol="BTCUSDT") # مثال سريع
    # يمكن استدعاء أي بوابات أخرى هنا
