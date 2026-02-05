<div dir="rtl">

# 📚 توثيق مجلد lab/ (قبل التنظيف)

**تاريخ التوثيق:** 2026-01-28 01:00  
**الحالة:** قبل التنظيف  

---

## 📊 الإحصائيات:
- **عدد الملفات في الجذر:** 24 ملف
- **عدد المجلدات الفرعية:** 4 مجلدات
- **الحجم الإجمالي:** ~2MB

---

## 🏛️ الملفات الأساسية (CORE - لا تُنقل):

### `SwingMACD_v10.py` ⭐⭐⭐
- **الوظيفة:** المؤشر الأساسي للنظام (MACD + Swing Detection)
- **مستخدم في:** `Judge_Sovereign_V3.py`, `theater.py`
- **الحالة:** 🔒 **لا يُمس**

### `SwingWaves_v2.py` ⭐⭐⭐
- **الوظيفة:** تحليل هيكل الموجات (Impulse vs Correction)
- **مستخدم في:** `Judge_Sovereign_Math.py`
- **الحالة:** 🔒 **لا يُمس**

### `theater.py` ⭐⭐
- **الوظيفة:** لوحة Streamlit للمراقبة الحية
- **التشغيل:** `streamlit run src/lab/theater.py`
- **المخرجات:** واجهة ويب تفاعلية
- **الحالة:** 🔒 **لا يُمس**

### `lab_engine.py` ⭐⭐
- **الوظيفة:** محرك المختبر للاختبارات المتجهية
- **الوظائف:**
  - `run_dynamic_golden_beast()` - اختبار استراتيجية GoldenBeast
  - `run_dynamic_sovereign_titan()` - اختبار استراتيجية Titan
- **الحالة:** 🔒 **لا يُمس**

---

## 📦 ملفات قابلة للأرشفة:

### `SwingMACD_v11.py`
- **الوظيفة:** نسخة محدثة من v10 مع Market Context
- **الحالة:** ⚠️ غير مستخدم (يمكن أرشفته)

### `SwingWaves.py`
- **الوظيفة:** النسخة الأولى من SwingWaves
- **الحالة:** ⚠️ مُستبدل بـ v2 (يمكن أرشفته)

### `SwingSovereignCorrection.py`
- **الوظيفة:** كاشف أنماط التصحيح (A-B-C)
- **الحالة:** ⚠️ تجريبي (يمكن أرشفته)

### `forge.py`
- **الوظيفة:** محاكي قرارات القضاة
- **الحالة:** ⚠️ تجريبي

### `forge_LON_NY.py`, `forge_LON_NY_onlyeonejude.py`, `forge_LON_NYall.py`, `forge_LON_NYall_v2.py`
- **الوظيفة:** نسخ مختلفة من محاكي جلسات لندن/نيويورك
- **الحالة:** ⚠️ تجريبي (يمكن أرشفتها)

### `forge_battle_reasoning_judge.py`, `forge_battle_triad_1asset.py`, `forge_battle_triad_2assets.py`
- **الوظيفة:** محاكيات معارك مختلفة
- **الحالة:** ⚠️ تجريبي

### `debug_rubber_band.py`, `analyze_dump_metrics.py`, `chart_test_judge.py`
- **الوظيفة:** أدوات تصحيح وتحليل
- **الحالة:** ⚠️ تجريبي

### `render_dump_chart.py`, `run_forge.py`
- **الوظيفة:** أدوات تشغيل ورسم
- **الحالة:** ⚠️ تجريبي

---

## 📂 المجلدات الفرعية:

### `forge/` (3 مجلدات فرعية)
- `battle/` - 7 ملفات (نسخة قديمة)
- `battleV2/` - 6 ملفات (نسخة متوسطة)
- `battleV3/` - 26 ملف (النسخة الحالية) ⭐

### `data/`
- بيانات مؤقتة للاختبارات

### `outputdata/` (11 ملف)
- `momentum_debug_*.csv` - ملفات تصحيح

---

## 📄 ملفات HTML:

### `battle_dump_chart.html` (387 KB)
- **الوظيفة:** رسم بياني لنتائج المعركة

### `judge_backtest_chart.html` (100 KB)
- **الوظيفة:** رسم بياني لاختبار القاضي

---

## 📝 ملفات JSON:

### `monitor.json` (37 KB)
- **الوظيفة:** بيانات المراقبة الحية لـ theater.py

### `monitor_council.json` (44 bytes)
- **الوظيفة:** بيانات المجلس

---

## 🔗 forge/battleV3/ (النسخة الحالية):

| الملف | الوظيفة |
|-------|---------|
| `battle_v3.py` | محرك المعركة الرئيسي ⭐ |
| `render_dump_chart.py` | رسم النتائج |
| `force_judge_trigger.py` | اختبار القاضي |
| `Judge_Sovereign_V3.py` | نسخة من القاضي (مكررة!) |
| `battle_extended.py` | معركة موسعة |
| `battle_math.py` | معركة رياضية |
| `verify_*.py` | ملفات تحقق (7 ملفات) |
| `test_*.py` | ملفات اختبار (4 ملفات) |
| `debug_*.py` | ملفات تصحيح (3 ملفات) |
| `*.json` | نتائج المعارك |
| `*.html` | رسوم بيانية |
| `*.log` | سجلات |
| `*.bat` | سكربتات تشغيل |

---

## ⚠️ ملاحظات مهمة:

1. **`forge/battleV3/Judge_Sovereign_V3.py`** - نسخة مكررة من `src/strategies/Judge_Sovereign_V3.py`
2. **ملفات كثيرة للتصحيح والاختبار** - يمكن أرشفتها
3. **النسخ القديمة من forge_*.py** - يمكن أرشفتها

</div>
