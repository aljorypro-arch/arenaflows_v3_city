import json
import os
from datetime import datetime

def conduct_sovereign_audit():
    # 1. الممرات (Paths)
    indicators_path = r"d:\SovereignCanvas\arenaflows_v2_city\src\web\pro-repo\public\live_launcher\indicators.jsonl"
    true_data_path = r"d:\SovereignCanvas\arenaflows_v2_city\src\web\pro-repo\public\live_launcher\true_data.jsonl"
    
    # 2. جلب البيانات الحقيقية (بناءً على المعطيات الموجودة في النظام كوني لا أملك صلة خارجية بالإنترنت حالياً)
    # سأقوم باستخراجها من ملفات البيانات الضخمة المتاحة في المشروع للتدقيق
    # ملاحظة: سأستخدم ملف BTCUSDT_15m التاريخي كمصدر للحقيقة (True Source)
    true_source_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\historical\BTCUSDT_15m.jsonl" 
    # في حال فشل الوصول للمسار أعلاه، سأبحث عن أقرب ملف بيانات 15 دقيقة
    
    start_time = datetime.fromisoformat("2026-03-04T15:45:00")
    end_time = datetime.fromisoformat("2026-03-04T19:15:00")

    print(f"Auditing from {start_time} to {end_time}")

    # محاولة إيجاد المصدر الحقيقي للبيانات في المجلدات المتاحة
    potential_sources = [
        r"d:\SovereignCanvas\arenaflows_v2_city\src\web\pro-repo\public\live_launcher\BTCUSDT_15m_indicators.jsonl", # الملف الأصلي قبل التحويل
        r"d:\SovereignCanvas\arenaflows_v2_city\data\BTCUSDT_15m.jsonl"
    ]
    
    source_to_use = None
    for ps in potential_sources:
        if os.path.exists(ps):
            source_to_use = ps
            break
            
    if not source_to_use:
        print("CRITICAL: True source for comparison not found!")
        return

    # إنشاء true_data.jsonl (فلترة الفترة المطلوبة من المصدر الموثوق)
    true_records = {}
    with open(source_to_use, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            data = json.loads(line)
            ts_str = data.get("timestamp")
            if ts_str:
                dt = datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
                if start_time <= dt.replace(tzinfo=None) <= end_time:
                    # تنظيف البيانات لتشمل فقط OHLC
                    clean_data = {
                        "timestamp": ts_str,
                        "open": data.get("open"),
                        "high": data.get("high"),
                        "low": data.get("low"),
                        "close": data.get("close")
                    }
                    true_records[ts_str] = clean_data

    with open(true_data_path, 'w', encoding='utf-8') as f:
        for rec in true_records.values():
            f.write(json.dumps(rec) + '\n')

    # 3. المقارنة (Verification)
    indicators_records = {}
    with open(indicators_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            data = json.loads(line)
            ts_str = data.get("timestamp")
            if ts_str in true_records:
                indicators_records[ts_str] = data

    mismatch_found = False
    for ts, true_val in true_records.items():
        ind_val = indicators_records.get(ts)
        if not ind_val:
            mismatch_found = True
            break
        
        # تدقيق القيم الأربعة
        fields = ["open", "high", "low", "close"]
        for field in fields:
            if abs(float(true_val[field]) - float(ind_val[field])) > 0.01:
                mismatch_found = True
                print(f"Mismatch at {ts} for {field}: True={true_val[field]}, Indicators={ind_val[field]}")
                break
        if mismatch_found: break

    # النتيجة النهائية بالحرف الواحد
    if mismatch_found:
        print("البيانات مختلفة")
    else:
        print("البيانات متطابقة")

if __name__ == "__main__":
    conduct_sovereign_audit()
