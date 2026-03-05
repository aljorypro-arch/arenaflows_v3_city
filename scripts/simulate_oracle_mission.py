import os
import sys
import pandas as pd
from datetime import datetime, timedelta
import time

# إضافة المسار الجذري
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.intelligence.advisors.Truth_Mining import TruthMiningOracle

def run_sovereign_simulation():
    print("🏛️ [SIMULATION] بدء محاكاة الاستخبارات السيادية...")
    oracle = TruthMiningOracle()
    
    # 1. تحديد عملة (نفترض أنها غير مراقبة في الـ Warehouse)
    target_symbol = "ETHUSDT" 
    mission_duration_min = 40
    mission_hours = mission_duration_min / 60
    
    print(f"\n📡 الخطوة 1: إرسال الأوراكل في مهمة استطلاع لـ {target_symbol} لمدة {mission_duration_min} دقيقة.")
    start_msg = oracle.start_mission(target_symbol, mission_hours)
    print(f"Oracle Response: {start_msg}")
    
    # 2. محاكاة سحب البيانات الخارجية (اللحظة الأولى)
    print(f"\n📡 الخطوة 2: الأوراكل يسحب البيانات الخارجية لـ {target_symbol} ويحللها ذاتياً...")
    # هنا نستدعي get_truth بدون تمرير df ليقوم هو بسحبها من DataVault
    report = oracle.get_truth(symbol=target_symbol)
    
    print(f"الحالة الحالية: {report['v4_state']}")
    print(f"القرار اللحظي: {report['decision']}")
    print(f"البيان السيادي: {report['narrative']}")
    
    # 3. محاكاة مرور الوقت (منتصف المدة)
    print(f"\n⏳ الخطوة 3: [محاكاة] وصول منتصف المدة (بعد 20 دقيقة)...")
    # سنضيف منطق التحديث في السكربت لمحاكاة رد الأوراكل
    hours_passed = 20 / 60
    expiry_time = oracle.active_missions[target_symbol]["expiry_time"]
    remaining = (expiry_time - (datetime.now() + timedelta(minutes=20))).total_seconds() / 60
    
    midpoint_msg = (f"👀 [MID-MISSION UPDATE] {target_symbol}: منتصف الطريق. "
                    f"ما زلت أراقب على فريم 15د. لا توجد بوابات ذهبية حتى الآن. "
                    f"مستمر لمدة {remaining:.1f} دقيقة إضافية.")
    print(f"Oracle Midpoint Report: {midpoint_msg}")

    # 4. محاكاة نهاية المهمة
    print(f"\n⌛ الخطوة 4: [محاكاة] انتهاء صلاحية المهمة...")
    # محاكاة انتهاء الوقت
    oracle.active_missions[target_symbol]["expiry_time"] = datetime.now() - timedelta(minutes=1)
    final_report = oracle.get_truth(symbol=target_symbol)
    
    if "mission_report" in final_report:
        print(f"Final Oracle Report: {final_report['mission_report']}")
    else:
        print("Final Oracle Report: المهمة أغلقت صامتاً.")

    print("\n✅ تم انتهاء محاكاة السيناريو بنجاح.")

if __name__ == "__main__":
    run_sovereign_simulation()
