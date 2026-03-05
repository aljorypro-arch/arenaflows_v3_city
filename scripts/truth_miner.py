import os
import sys
import pandas as pd
import numpy as np
import logging
from datetime import timedelta

# إضافة المسار الجذري للنظام
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("Truth_Miner")

CACHE_DIR = os.path.join(project_root, "data", "validity_test", "cache")

def mine_the_truth(symbol="BTCUSDT"):
    """
    محرك استنطاق الحقيقة (The Truth Miner)
    يقرأ الخزينة الموحدة ويحلل العوائد عبر تتبع السعر الفعلي لاستخراج القواعد الذهبية.
    """
    vault_path = os.path.join(CACHE_DIR, f"unified_relational_vault_{symbol}.parquet")
    if not os.path.exists(vault_path):
        logger.error("❌ الخزينة الموحدة غير موجودة. يرجى بناء الخزينة أولاً.")
        return

    # تحميل الخزينة
    df = pd.read_parquet(vault_path)
    logger.info(f"💎 بدأ التنقيب في ذاكرة {len(df)} شمعة متزامنة...")

    # نحتاج لربط العوائد الحقيقية (Future Returns) لكل شمعة
    # لتبسيط العملية، سنفترض أننا نريد معرفة "أقصى ربح ممكن خلال 48 ساعة" لكل شمعة في الخزينة
    # ملاحظة: هذا يتطلب بيانات الدقيقة الأصلية لحساب العائد بدقة
    from src.data.data_vault import DataVault
    vault = DataVault()
    df_1m = vault.get_data(symbol, "1m", start_date=df.index.min(), end_date=df.index.max() + timedelta(hours=48))

    logger.info("⏳ حساب العوائد المستقبلية (48 ساعة) لكل شمعة في الخزينة...")
    future_returns = []
    for ts in df.index:
        # تتبع 48 ساعة
        end_ts = ts + timedelta(hours=48)
        trace = df_1m[(df_1m.index > ts) & (df_1m.index <= end_ts)]
        if not trace.empty:
            entry_p = df.loc[ts, 'close']
            max_p = trace['high'].max()
            ret = (max_p - entry_p) / entry_p * 300 # افتراض رافعة مالية أو فقط نسبة مئوية مكبرة للوضوح
            future_returns.append(ret / 300) # العودة للنسبة الحقيقية
        else:
            future_returns.append(0)
    
    df['future_max_ret_48h'] = future_returns

    # --- استنطاق العلاقات ---
    logger.info("-" * 50)
    logger.info("🔍 نتائج التنقيب عن الحقيقة (Golden Rules Extraction):")

    # القاعدة 1: البحث عن أفضل 'v4_state'
    state_perf = df.groupby('v4_state')['future_max_ret_48h'].mean().sort_values(ascending=False)
    logger.info(f"🏆 أفضل الحالات الهيكلية لـ V4 أداءً:\n{state_perf.head(3)}")

    # القاعدة 2: البحث عن "الكسر الذهبي" (Uranus BOS/MSS + V4 Strength)
    high_strength_bos = df[(df['v4_strength'] > 0.6) & (df['u_last_event'] == 'BOS') & (df['u_last_event_dir'] == 'UP')]
    avg_ret_bos = high_strength_bos['future_max_ret_48h'].mean()
    logger.info(f"✨ متوسط الربح عند [V4 Strength > 0.6] مع [Uranus BOS UP]: {avg_ret_bos:.2%}")

    # القاعدة 3: ملامسة مناطق الطلب (Order Blocks)
    ob_touches = df[df['u_ob_count'] > 0]
    avg_ret_ob = ob_touches['future_max_ret_48h'].mean()
    logger.info(f"🛡️ متوسط الربح عند التواجد داخل [Order Block]: {avg_ret_ob:.2%}")

    # القاعدة 4: الفتحة السيادية (The Sovereign Gap)
    # توافق ZIGZAG_BULL مع OB و فجوة FVG
    sovereign_gap = df[(df['v4_state'] == 'ZIGZAG_BULL') & (df['u_ob_count'] > 0) & (df['u_fvg_count'] > 0)]
    avg_ret_sov = sovereign_gap['future_max_ret_48h'].mean()
    logger.info(f"👑 'الفتحة السيادية' (ZIGZAG + OB + FVG) - متوسط الربح: {avg_ret_sov:.2%}")

    logger.info("-" * 50)
    
    # حفظ نتائج التنقيب في تقرير فني
    report_path = os.path.join(project_root, "docs", "truth_mining_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# ⛏️ تقرير التنقيب عن الحقيقة (Truth Mining Report)\n\n")
        f.write(f"تم استنطاق الخزينة الموحدة لـ {symbol} عبر تحليل {len(df)} نقطة زمنية.\n\n")
        f.write("## 🏆 النتائج المستخرجة إحصائياً:\n\n")
        f.write(f"1. **أفضل حالة:** {state_perf.index[0]} بمتوسط عائد {state_perf.iloc[0]:.2%}\n")
        f.write(f"2. **الكسر الذهبي:** BOS UP مع قوة V4 > 0.6 يحقق {avg_ret_bos:.2%}\n")
        f.write(f"3. **مناطق السيادة:** التواجد في OB يحقق {avg_ret_ob:.2%}\n")
        f.write(f"4. **الفتحة السيادية الموحدة:** تحقق {avg_ret_sov:.2%}\n\n")
        f.write("---\n*تم استخراج هذه القواعد آلياً من الذاكرة الموحدة للنظام.*")

    logger.info(f"💾 تم حفظ تقرير التنقيب في: {report_path}")

if __name__ == "__main__":
    mine_the_truth()
