import os
import sys
import pandas as pd
from datetime import datetime, timedelta

# إضافة المسار الجذري
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.intelligence.advisors.Truth_Mining import TruthMiningOracle

def run_urgent_scenario():
    print("🏛️ [SIMULATION] بدء اختبار تعدد البعثات والذاكرة السيادية...")
    oracle = TruthMiningOracle()

    # 1. إطلاق المهمة الأولى (الهادئة)
    symbol_a = "ETHUSDT"
    print(f"\n📡 المهمة 1: مراقبة {symbol_a} لمدة ساعتين.")
    oracle.start_mission(symbol_a, 2)

    # 2. فجأة! مهمة عاجلة لعملة أخرى قبل انتهاء الأولى
    symbol_b = "BTCUSDT"
    print(f"\n🚨 مهمة عاجلة! القائد يطلب مراقبة {symbol_b} فوراً لمدة 30 دقيقة.")
    oracle.start_mission(symbol_b, 0.5)

    # 3. التحقق من "تعدد الشخصيات" (Multi-Tasking)
    print(f"\n🔍 حالة البعثات في ذاكرة الأوراكل اللحظية:")
    for sym, m in oracle.active_missions.items():
        print(f" - [{sym}]: الحالة {m['status']} | تنتهي في {m['expiry_time']}")

    # 4. الاستنطاق واللحاق بالذاكرة (Memory Integrity)
    print(f"\n📡 استنطاق الذاكرة لـ {symbol_b} (البحث عن بوابات سابقة):")
    # محاكاة سحب البيانات لـ BTC
    report_b = oracle.get_truth(symbol=symbol_b)
    
    # هنا نتأكد من وجود "حكم سابق" (الذاكرة الـ 24 ساعة)
    if "past_event" in report_b:
        past = report_b['past_event']
        print(f"📜 [MEMORY FOUND!] فُتحت بوابة لـ {symbol_b} قبل {past['hours_ago']:.1f} ساعة.")
        print(f"💡 نصيحة الأوراكل: {report_b['narrative']}")
    else:
        print(f"📭 [NO MEMORY] لا يوجد سجل بوابات لـ {symbol_b} في الـ 24 ساعة الماضية.")

    print("\n✅ انتهى سيناريو تعدد المهام. الأوراكل أثبت قدرته على الفصل التاريخي واللحظي.")

if __name__ == "__main__":
    run_urgent_scenario()
