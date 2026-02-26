"""اختبار سريع لمكتبة MACDSignals على بيانات حقيقية."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
from src.libraries.indicators.macd_signals import MACDSignalsEngine, MACDSignalType

# تحميل البيانات الحقيقية
df = pd.read_csv("data/flashback_data_15m.csv")
if "timestamp" not in df.columns and "time" in df.columns:
    df["timestamp"] = df["time"]
print(f"✅ Loaded {len(df)} candles")

engine = MACDSignalsEngine()

# اختبار على آخر 300 شمعة مع تمرير كل شمعة
cross_count = {t: 0 for t in MACDSignalType}
first_signals = []

for i in range(60, min(len(df), 500)):
    window = df.iloc[:i]
    sigs   = engine.detect(window)
    for s in sigs:
        cross_count[s.signal_type] += 1
        if len(first_signals) < 5:
            first_signals.append(s)

print("\n📊 نتائج الكشف:")
print("="*60)
for stype, cnt in cross_count.items():
    if cnt > 0:
        print(f"   [{cnt:3d}x] {stype.value}")

print("\n🔍 أول 5 إشارات مكتشفة:")
print("="*60)
for s in first_signals:
    print(f"   [{s.signal_type.value}]")
    print(f"   Direction: {s.direction} | Conf: {s.confidence:.0%}")
    print(f"   Price: {s.price:.2f} | MACD: {s.macd_value:.4f}")
    print(f"   → {s.description}")
    print()
