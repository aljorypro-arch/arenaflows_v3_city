import os
import sys
import pandas as pd
import numpy as np
import json
import logging

# إضافة المسار الجذري للنظام
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("Relational_Vault_Builder")

CACHE_DIR = os.path.join(project_root, "data", "validity_test", "cache")

def build_unified_vault(symbol="BTCUSDT"):
    """
    يقوم بدمج كاش SwingMACD وكاش Uranus في ملف Parquet موحد (كل صف = شمعة).
    هذا هو حجر الأساس للتحليلات الإحصائية المتقدمة.
    """
    v4_path = os.path.join(CACHE_DIR, f"v4_signals_{symbol}.npy")
    uranus_path = os.path.join(CACHE_DIR, f"uranus_signals_{symbol}.npy")

    if not os.path.exists(v4_path) or not os.path.exists(uranus_path):
        logger.error("❌ أحد ملفات الكاش مفقودة. يرجى تشغيل المولدات أولاً.")
        return

    # تحميل البيانات
    v4_raw = np.load(v4_path, allow_pickle=True)
    uranus_raw = np.load(uranus_path, allow_pickle=True)

    # تحويل V4 إلى DataFrame
    df_v4 = pd.DataFrame(list(v4_raw))
    df_v4.set_index('timestamp', inplace=True)
    # إضافة بادئة لتمييز الأعمدة
    df_v4.columns = [f"v4_{col}" if col != 'close' else col for col in df_v4.columns]

    # تحويل Uranus إلى DataFrame مع تبسيط البيانات المعقدة (Flattening)
    uranus_processed = []
    for item in uranus_raw:
        # تبسيط الأحداث: عدد الأحداث في هذه الشمعة ونوع آخر حدث
        events = item.get('events', [])
        last_event = events[-1]['type'] if events else "NONE"
        last_event_dir = events[-1]['direction'] if events else "NONE"
        
        # تبسيط المناطق: عدد المناطق النشطة (OB, FVG)
        zones = item.get('active_zones', [])
        ob_count = len([z for z in zones if z['type'].name == 'ORDER_BLOCK'])
        fvg_count = len([z for z in zones if z['type'].name == 'FVG'])
        
        uranus_processed.append({
            "timestamp": item['timestamp'],
            "u_trend": item['trend'],
            "u_event_count": len(events),
            "u_last_event": last_event,
            "u_last_event_dir": last_event_dir,
            "u_ob_count": ob_count,
            "u_fvg_count": fvg_count,
        })
    
    df_uranus = pd.DataFrame(uranus_processed)
    df_uranus.set_index('timestamp', inplace=True)

    # الدمج السيادي (Inner Join) لضمان تزامن البيانات
    unified_df = df_v4.join(df_uranus, how='inner')

    # حفظ الملف بصيغة Parquet (أسرع وأذكى) و CSV (للمعاينة)
    vault_path_parquet = os.path.join(CACHE_DIR, f"unified_relational_vault_{symbol}.parquet")
    vault_path_csv = os.path.join(CACHE_DIR, f"unified_relational_vault_{symbol}.csv")
    
    unified_df.to_parquet(vault_path_parquet)
    unified_df.to_csv(vault_path_csv)

    logger.info(f"✅ تم بناء الخزينة الموحدة بنجاح!")
    logger.info(f"📊 حجم البيانات: {len(unified_df)} شمعة")
    logger.info(f"📂 الملفات: Parquet و CSV في {CACHE_DIR}")
    
    # استعراض الإمكانيات الإحصائية
    show_possibilities(unified_df)
    return unified_df

def show_possibilities(df):
    """
    أمثلة على العلاقات العقدية التي يمكن استخراجها الآن في ثانية واحدة.
    """
    logger.info("-" * 50)
    logger.info("🔭 استشراف الإمكانيات الإحصائية:")
    
    # 1. علاقة ZIGZAG_BULL بوجود Order Blocks
    zigzag_obs = df[(df['v4_state'] == 'ZIGZAG_BULL') & (df['u_ob_count'] > 0)]
    logger.info(f"🔹 عدد مرات تزامن [ZIGZAG_BULL] مع وجود [Order Block]: {len(zigzag_obs)}")
    
    # 2. توافق الاتجاه بين المحركين
    consensus = df[df['v4_trend'] == df['u_trend']]
    logger.info(f"🔹 نسبة اتفاق الاتجاه بين V4 وأورانوس: {(len(consensus)/len(df)*100):.2f}%")
    
    # 3. إشارات V4 القوية التي تأتي بعد كسر هيكل صعودي (BOS UP)
    high_conf_bos = df[(df['v4_confidence'] > 0.8) & (df['u_last_event'] == 'BOS') & (df['u_last_event_dir'] == 'UP')]
    logger.info(f"🔹 إشارات V4 عالية الثقة المتزامنة مع BOS صعودي: {len(high_conf_bos)}")
    logger.info("-" * 50)

if __name__ == "__main__":
    build_unified_vault()
