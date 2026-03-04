# ==============================================================================
# 🧪 SOVEREIGN EQUIVALENCE TEST
# الهدف: إثبات أن w1 و w2 يكتشفان نفس نقاط الـ Swing بالضبط
# على نفس البيانات وبنفس النافذة الزمنية
# ==============================================================================

import sys
import os
import importlib.util
import pandas as pd
import logging

logging.disable(logging.CRITICAL)  # إسكات كل الـ loggers

# ==============================================================================
# 🔧 تحميل النسختين كموديولات مستقلة
# ==============================================================================

BASE = os.path.dirname(__file__)

def load_engine(path: str, alias: str):
    """تحميل ملف Python كموديول مستقل باسم مخصص."""
    spec = importlib.util.spec_from_file_location(alias, path)
    mod  = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

w1_mod = load_engine(os.path.join(BASE, "w1", "swingmacd_sovereign_v4.py"), "engine_w1")
w2_mod = load_engine(os.path.join(BASE, "w2", "swingmacd_sovereign_v4.py"), "engine_w2")

engine_w1 = w1_mod.SwingMACD_Sovereign_V4()
engine_w2 = w2_mod.SwingMACD_Sovereign_V4()

# ==============================================================================
# 📂 تحميل البيانات الحقيقية
# ==============================================================================

PROJECT_ROOT = os.path.abspath(os.path.join(BASE, "..", "..", ".."))
DATA_PATH    = os.path.join(PROJECT_ROOT, "data", "flashback_data_15m.csv")

if not os.path.exists(DATA_PATH):
    print(f"❌ DATA NOT FOUND: {DATA_PATH}")
    sys.exit(1)

df_raw = pd.read_csv(DATA_PATH)
if "timestamp" not in df_raw.columns and "time" in df_raw.columns:
    df_raw["timestamp"] = pd.to_datetime(df_raw["time"]).astype(int) // 10**6

if "timestamp" in df_raw.columns:
    df_raw["timestamp"] = pd.to_datetime(df_raw["timestamp"], unit="ms")
    df_raw.set_index("timestamp", inplace=True)

# ==============================================================================
# 🧪 دوال المقارنة
# ==============================================================================

def extract_swings(result: dict) -> list:
    """استخراج نقاط Swing بصيغة قابلة للمقارنة."""
    swings = result.get("swings", [])
    return [
        {
            "index"    : s.index,
            "type"     : s.type,
            "price"    : round(float(s.price), 4),
            "structure": s.structure,
        }
        for s in swings
    ]

def run_test(window_size: int, start: int, label: str) -> bool:
    """تشغيل مقارنة واحدة على نافذة محددة."""
    df_slice = df_raw.iloc[start : start + window_size].copy()

    r1 = engine_w1.calculate(df_slice.copy(), skip_history=True)
    r2 = engine_w2.calculate(df_slice.copy(), skip_history=True)

    s1 = extract_swings(r1)
    s2 = extract_swings(r2)

    passed = (s1 == s2)

    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"  {status} | {label} | w1={len(s1)} swings | w2={len(s2)} swings", end="")

    if not passed:
        print()
        # إظهار الفروقات فقط
        max_len = max(len(s1), len(s2))
        print(f"  {'IDX':>5} | {'w1 TYPE':>8} | {'w1 PRICE':>12} | {'w2 TYPE':>8} | {'w2 PRICE':>12} | MATCH")
        print(f"  {'-'*65}")
        for i in range(max_len):
            a = s1[i] if i < len(s1) else None
            b = s2[i] if i < len(s2) else None
            match = "✅" if a == b else "❌"
            a_type  = a["type"]  if a else "—"
            a_price = a["price"] if a else "—"
            b_type  = b["type"]  if b else "—"
            b_price = b["price"] if b else "—"
            idx     = a["index"] if a else (b["index"] if b else "?")
            print(f"  {idx:>5} | {a_type:>8} | {str(a_price):>12} | {b_type:>8} | {str(b_price):>12} | {match}")
    else:
        # عرض ملخص الـ swings المكتشفة
        print(f" → [{', '.join(s['type']+'@'+str(s['index']) for s in s1[:6])}{'...' if len(s1) > 6 else ''}]")

    return passed

# ==============================================================================
# 🚀 تشغيل مجموعة اختبارات متنوعة
# ==============================================================================

print()
print("=" * 70)
print("🧪 SOVEREIGN SWING EQUIVALENCE TEST — w1 vs w2")
print("=" * 70)
print(f"📂 Data : {DATA_PATH}")
print(f"📏 Total rows: {len(df_raw)}")
print()

total_len = len(df_raw)
tests = [
    (100, 0,             "First 100 rows"),
    (100, 200,           "Rows 200-300"),
    (100, 500,           "Rows 500-600"),
    (100, total_len-101, "Last 100 rows"),
    (150, 100,           "Window 150 rows @ 100"),
    (50,  300,           "Window 50 rows  @ 300"),
]

results = []
for window, start, label in tests:
    if start < 0: start = 0
    if start + window > total_len:
        start = total_len - window
    results.append(run_test(window, start, label))

print()
print("=" * 70)
passed_n = sum(results)
total_n  = len(results)
if passed_n == total_n:
    print(f"🏆 ALL {total_n}/{total_n} TESTS PASSED — النسختان متطابقتان 100%")
else:
    print(f"⚠️  {passed_n}/{total_n} PASSED — يوجد فروقات، راجع الأعلى")
print("=" * 70)
print()
