<div dir="rtl">

# 📜 دستور نظام الوميض الارتدادي (Flashback Launcher)

هذا المستند يمثل العقد السيادي والمنظم لنظام الـ Flashback داخل بيئة **ArenaFlows**.

## 1. الهوية والهدف
نظام الـ `flashback_launcher` هو الجسر الواصل بين المحركات البرمجية (Python) وواجهة العرض السيادية (Frontend). وظيفته الأساسية هي أتمتة تدفق البيانات وتجهيزها للعرض الفوري.

## 2. ميثاق مسارات البيانات
يتم صب جميع المخرجات في مسار موحد لا يقبل التغيير العشوائي:
- **المسار الفعلي:** `src/web/pro-repo/public/flashback_launcher/`
- **المسار الافتراضي (URL):** `/flashback_launcher/`

## 3. العقد التقني (The Contract)
أي عملية تشغيل عبر اللانشر يجب أن تضمن وجود 5 ملفات أساسية لضمان استقرار الواجهة، وبادئة الملفات (`prefix`) يجب أن تطابق اسم ملف الـ CSV المستخدم:

1. `prefix_candle_events.jsonl` (بيانات الشموع والأحداث)
2. `prefix_all_events_summary.log` (ملخص الجلسة النصي)
3. `prefix_cognition_events.log` (سجل تفكير العملاء)
4. `prefix_orchestrator.log` (سجل تنسيق الجلسة)
5. `prefix_reign_all_events.log` (السجل الشامل للشفافية)
6. `prefix_all_events_summary.json` (بيانات التداول المهيأة للجدول)

## 4. التشغيل السيادي (Operational Commands)
يتم التشغيل حصراً عبر اللانشر لضمان تفعيل البيئات الصحيحة:

```bash
# التشغيل الافتراضي (SIDEWAYS)
python scripts/flashback_launcher.py

# تشغيل سيناريو محدد
python scripts/flashback_launcher.py --csv BTCUSDT_15m_UPTREND.csv

# تشغيل بدون فتح السيرفر
python scripts/flashback_launcher.py --no-server
```

## 5. قواعد السلامة
- **تصفير الحالة:** يقوم النظام تلقائياً بقتل أي عمليات `Node.js` سابقة قبل التشغيل لضمان عدم تداخل البورتات.
- **البيئة:** يتم تفعيل بيئة `conda activate nodeenv` آلياً داخل نافذة مستقلة.
- **الحماية:** أي ملف مفقود يتم تعويضه بـ `placeholder` فارغ لمنع كسر الواجهة (Error 404).

---
**تم التثبيت بتاريخ:** 2026-03-04
**الحالة:** سيادي - مستقر
</div>
