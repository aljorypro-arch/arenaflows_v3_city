<div dir="rtl">

# 📜 دليل مجلد lab/ (بعد التنظيف)

**تاريخ التوثيق:** 2026-01-28 01:05  
**الحالة:** بعد التنظيف ✅  

---

## 📊 الهيكل الجديد:

```
src/lab/
├── SwingMACD_v10.py      ← 🔒 الأساس (لا يُمس)
├── SwingWaves_v2.py      ← 🔒 مستخدم في Judge_Math
├── theater.py            ← 🔒 لوحة Streamlit
├── lab_engine.py         ← 🔒 محرك المختبر
├── monitor.json          ← بيانات المراقبة
├── monitor_council.json  ← بيانات المجلس
│
├── archive/              ← 📦 الملفات القديمة (16 ملف)
├── charts/               ← 📊 الرسوم البيانية (2 ملف)
├── forge/                ← 🔥 محاكيات المعارك
├── outputdata/           ← 📁 نتائج الاختبارات
└── data/                 ← 📁 بيانات مؤقتة
```

---

## 🔒 الملفات الأساسية (CORE):

### `SwingMACD_v10.py` ⭐⭐⭐
**الوظيفة:** المؤشر الأساسي للنظام
- يحسب MACD (12, 26, 9)
- يكتشف القمم والقيعان (Swing Detection)
- يضيف سياق السوق (Trend, Momentum, Wave)

**مستخدم في:**
- `src/strategies/Judge_Sovereign_V3.py`
- `src/lab/theater.py`

**طريقة الاستخدام:**
```python
from src.lab.SwingMACD_v10 import SwingMACD_v10

sm = SwingMACD_v10()
results = sm.calculate(df)  # df must have: timestamp, open, high, low, close
```

---

### `SwingWaves_v2.py` ⭐⭐⭐
**الوظيفة:** تحليل هيكل الموجات
- يحلل الدفع vs التصحيح (Impulse vs Correction)
- يحسب مستويات Fibonacci

**مستخدم في:**
- `src/strategies/Judge_Sovereign_Math.py`

**طريقة الاستخدام:**
```python
from src.lab.SwingWaves_v2 import SwingWaves_v2

sw = SwingWaves_v2()
results = sw.analyze_structure(df)
```

---

### `theater.py` ⭐⭐
**الوظيفة:** لوحة مراقبة حية (Streamlit Dashboard)
- يعرض أوزان القضاة
- يعرض الشارت مع SwingMACD
- يعرض سجل المحكمة

**التشغيل:**
```bash
streamlit run src/lab/theater.py
```

**المتطلبات:**
- `src/lab/monitor.json` (بيانات من reign_sovereign_v3.py)
- `data/court_live/sovereign_court.db` (قاعدة المحكمة)

---

### `lab_engine.py` ⭐⭐
**الوظيفة:** محرك اختبار متجه للاستراتيجيات
- `run_dynamic_golden_beast()` - اختبار GoldenBeast
- `run_dynamic_sovereign_titan()` - اختبار Titan

**طريقة الاستخدام:**
```python
from src.lab.lab_engine import LabEngine

engine = LabEngine(df)
signals = engine.run_dynamic_sovereign_titan({
    "ema_fast": 9,
    "ema_slow": 21,
    "trend_gate": 50
})
```

---

## 📦 archive/ (الملفات القديمة):

| الملف | الوظيفة |
|-------|---------|
| `SwingMACD_v11.py` | نسخة محدثة (غير مستخدمة) |
| `SwingWaves.py` | النسخة الأولى (مُستبدلة بـ v2) |
| `SwingSovereignCorrection.py` | كاشف أنماط A-B-C |
| `forge.py` | محاكي قديم |
| `forge_LON_NY*.py` | محاكيات لندن/نيويورك |
| `forge_battle_*.py` | محاكيات معارك |
| `debug_*.py` | أدوات تصحيح |
| `analyze_dump_metrics.py` | تحليل metrics |
| `chart_test_judge.py` | اختبار رسم القاضي |
| `render_dump_chart.py` | رسم النتائج |
| `run_forge.py` | مشغل المحاكي |

---

## 📊 charts/ (الرسوم البيانية):

| الملف | الحجم | الوظيفة |
|-------|-------|---------|
| `battle_dump_chart.html` | 387 KB | نتائج المعركة |
| `judge_backtest_chart.html` | 100 KB | backtest القاضي |

---

## 🔥 forge/ (محاكيات المعارك):

```
forge/
├── battle/      ← النسخة القديمة (7 ملفات)
├── battleV2/    ← النسخة المتوسطة (6 ملفات)
└── battleV3/    ← النسخة الحالية ⭐ (26 ملف)
```

### forge/battleV3/ (الأهم):
| الملف | الوظيفة |
|-------|---------|
| `battle_v3.py` | محرك المعركة الرئيسي ⭐ |
| `force_judge_trigger.py` | اختبار القاضي |
| `render_dump_chart.py` | رسم النتائج |

---

## ⚠️ ملاحظات:

1. **لا تعدل** `SwingMACD_v10.py` - هو الأساس!
2. **`forge/battleV3/Judge_Sovereign_V3.py`** نسخة مكررة (يمكن حذفها لاحقاً)
3. **outputdata/** يحتوي ملفات debug قديمة (يمكن تنظيفها)

</div>
