<div dir="rtl">

# 📜 دليل السكربتات الشامل (Scripts Reference)

**تاريخ التوثيق:** 2026-01-28  
**عدد السكربتات:** 27 ملف  

---

## 🚀 نقاط الإطلاق الرئيسية

### ⭐ `reign_sovereign_v3.py` - نقطة الإطلاق الحية
**الوظيفة:** نقطة الإطلاق الرئيسية للنظام الحي (Sovereign V3)  
**التشغيل:**
```bash
python scripts/reign_sovereign_v3.py
```
**الوظائف:**
- تشغيل مجلس الحكمة (Council of Wisdom)
- جدولة الجلسات كل 5 دقائق
- ربط BinanceLive + القضاة + المنفذ
- نظام PROCLAMATION للرسائل الهامة

**المخرجات:**
- `logs/reign_v3.log` - سجل العمليات الكامل
- `data/karma_ledger.json` - أوزان القضاة
- `sovereign_court.db` - أرشيف الجلسات

**التبعيات:**
- `src.court.council`
- `src.agents.binance_live`
- `src.agents.binance_executor_v3`
- `src.court.position_manager`

---

### `live_mission.py` - المهمة الحية القديمة
**الوظيفة:** نظام التداول الحي الإصدار القديم  
**التشغيل:**
```bash
python scripts/live_mission.py --symbols BTCUSDT,ETHUSDT
```
**الحالة:** ⚠️ **مُستبدل** بـ `reign_sovereign_v3.py`

**المخرجات:**
- `logs/live_mission.log`

---

## 🏭 أدوات الترجمة والتوليد

### `compile_strats.py` - مترجم ArenaScript
**الوظيفة:** تحويل ملفات `.arena` إلى Python  
**التشغيل:**
```bash
python scripts/compile_strats.py
```
**المدخلات:**
- يقرأ من: `src/strategies/codeArena/*.arena`

**المخرجات:**
- يكتب في: `src/strategies/*.py`

**التبعيات:**
- `src.compiler.transpiler`
- `src.compiler.validator`

---

### `arena_wizard.py` - معالج الاستراتيجيات بالذكاء الاصطناعي
**الوظيفة:** توليد استراتيجيات ArenaScript من وصف نصي باستخدام Ollama  
**التشغيل:**
```bash
python scripts/arena_wizard.py "استراتيجية تشتري عند تقاطع متوسطين 9 و 21"
```
**المتطلبات:**
- Ollama محلي: `ollama run deepseek-coder:6.7b`

**المخرجات:**
- ملف `.arena` جديد (اختياري بعد الموافقة)

---

### `transpile_all.py` - ترجمة جميع الملفات
**الوظيفة:** ترجمة جماعية لكل ملفات ArenaScript  
**التشغيل:**
```bash
python scripts/transpile_all.py
```

---

## 📥 أدوات البيانات

### `download_historical_data.py` - جالب البيانات التاريخية
**الوظيفة:** تحميل شموع OHLCV من Binance وحفظها في Parquet  
**التشغيل:**
```bash
python scripts/download_historical_data.py --symbol BTCUSDT,ETHUSDT --interval 1m --days 7
```
**الخيارات:**
- `--symbol`: العملات (مفصولة بفاصلة)
- `--interval`: الإطار الزمني (1m, 5m, 1h...)
- `--days`: عدد الأيام

**المخرجات:**
- `data/parquet_db/BTCUSDT_1m.parquet`
- `data/parquet_db/ETHUSDT_1m.parquet`

**التبعيات:**
- `binance.client`
- `pandas`
- `pyarrow`

---

## 🧪 أدوات الاختبار والمحاكاة

### `strategy_tournament.py` - بطولة الاستراتيجيات
**الوظيفة:** مسابقة بين جميع الاستراتيجيات على بيانات تاريخية  
**التشغيل:**
```bash
python scripts/strategy_tournament.py
```
**الوظائف:**
- يحمل كل الاستراتيجيات تلقائياً
- يشغلها على 2000 شمعة
- يحسب ROI و Win Rate لكل واحدة
- يعرض ترتيب النهائي

**المخرجات:**
- جدول الترتيب في الـ Terminal

---

### `replay_mission.py` - مهمة إعادة البث
**الوظيفة:** اختبار استراتيجية على بيانات تاريخية  
**التشغيل:**
```bash
python scripts/replay_mission.py
```
**الوظائف:**
- يستخدم SovereignReplay V2
- 2000 شمعة بسرعة 200x

---

### `time_warp_runner.py` - مشغل طي الزمان
**الوظيفة:** اختبار سريع للثالوث (Chronos + Oracle + Wave)  
**التشغيل:**
```bash
python scripts/time_warp_runner.py
```
**الوظائف:**
- 50 شمعة بسرعة 0.5 ثانية

---

### `forensic_mission.py` - مهمة التحقيق الجنائي
**الوظيفة:** محاكاة تاريخية كاملة مع تسجيل قرارات القضاة  
**التشغيل:**
```bash
python scripts/forensic_mission.py --days 7 --speed 100 --symbol BTCUSDT
```
**الخيارات:**
- `--days`: عدد الأيام
- `--speed`: سرعة المحاكاة
- `--symbol`: العملة

**المخرجات:**
- `logs/forensic_mission.log`
- قرارات مسجلة في قاعدة البيانات

---

### `reign_flashback_sovereign.py` - كبسولة الزمن
**الوظيفة:** محاكاة كاملة للنظام قبل 3 أيام  
**التشغيل:**
```bash
python scripts/reign_flashback_sovereign.py
```
**الوظائف:**
- يحاكي كل شيء: Chronos, Oracle, Wave, Hunters
- يسجل كل القرارات

---

## 🔍 أدوات التحليل والتشخيص

### `analyze_volatility.py` - تحليل التذبذب
**الوظيفة:** تحليل حركة السوق في آخر 3 أيام  
**التشغيل:**
```bash
python scripts/analyze_volatility.py
```
**المخرجات:**
- أعلى/أدنى سعر
- نسبة الحركة الإجمالية
- أكبر 5 شموع

---

### `analyze_hunters.py` - إحصائيات الصيادين
**الوظيفة:** تحليل أداء كل استراتيجية من قاعدة البيانات  
**التشغيل:**
```bash
python scripts/analyze_hunters.py
```
**المخرجات:**
- جدول الصيادين ونسبة كل واحد

**المتطلبات:**
- `data/court/judicial_memory.db`

---

### `diagnose_vetoes.py` - تشخيص الرفض
**الوظيفة:** معرفة لماذا رُفضت صفقات معينة  
**التشغيل:**
```bash
python scripts/diagnose_vetoes.py
```
**المخرجات:**
- قائمة الصفقات المرفوضة وأسبابها

---

### `final_forensic_audit.py` - التشريح الجنائي النهائي
**الوظيفة:** تحليل شامل لكل محاولات الصيد  
**التشغيل:**
```bash
python scripts/final_forensic_audit.py
```
**المخرجات:**
- عدد الصفقات المقبولة vs المرفوضة
- تصنيف أسباب الرفض (Chronos vs القضاة)

---

### `inspect_crash.py` - تحقيق في الانهيار
**الوظيفة:** تحليل لماذا لم يصطد النظام انهيار معين  
**التشغيل:**
```bash
python scripts/inspect_crash.py
```
**الوظائف:**
- يحلل الشموع حول وقت الانهيار
- يتحقق من شروط كل استراتيجية

---

### `strategy_autopsy.py` - تشريح الاستراتيجيات
**الوظيفة:** مقارنة أداء Titan و WhaleHunter في لحظة معينة  
**التشغيل:**
```bash
python scripts/strategy_autopsy.py
```

---

## 🧹 أدوات الصيانة

### `tabula_rasa.py` - المسح الشامل
**الوظيفة:** حذف جميع السجلات والبيانات المؤقتة  
**التشغيل:**
```bash
python scripts/tabula_rasa.py
```
**⚠️ تحذير:** يحذف:
- `logs/`
- `data/court/`
- `data/court_live/`

---

### `tabula_rasa_v3.py` - المسح للإصدار الثالث
**الوظيفة:** نسخة محدثة من المسح  
**التشغيل:**
```bash
python scripts/tabula_rasa_v3.py
```

---

### `legacy_updater.py` - محدث الإرث
**الوظيفة:** تحديث الملفات القديمة للتوافق مع الإصدار الجديد  

---

## 📊 سكربتات خاصة

### `mission_1month.py` - مهمة شهر
**الوظيفة:** محاكاة لمدة شهر كامل  

### `mission_3month.py` - مهمة 3 أشهر
**الوظيفة:** محاكاة لمدة 3 أشهر  

### `simulate_no_judge.py` - محاكاة بدون قضاة
**الوظيفة:** اختبار النظام بدون تدخل القضاة  

### `runner.py` - مشغل عام
**الوظيفة:** مشغل أساسي للاختبارات  

### `test_ai_bridge.py` - اختبار جسر الذكاء
**الوظيفة:** اختبار الاتصال بـ Ollama  

---

## 📁 الملخص حسب الفئة

| الفئة | السكربتات |
|-------|-----------|
| **الإطلاق الحي** | `reign_sovereign_v3.py`, `live_mission.py` |
| **الترجمة** | `compile_strats.py`, `arena_wizard.py`, `transpile_all.py` |
| **البيانات** | `download_historical_data.py` |
| **الاختبار** | `strategy_tournament.py`, `replay_mission.py`, `forensic_mission.py` |
| **التحليل** | `analyze_*.py`, `diagnose_*.py`, `inspect_*.py` |
| **الصيانة** | `tabula_rasa*.py`, `legacy_updater.py` |

</div>
