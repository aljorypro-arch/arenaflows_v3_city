<div dir="rtl">

# 📊 دليل تصدير Canvas المستقل (Standalone Canvas Export Guide)

## 🎯 الهدف
تحويل نتائج تدقيق Bull Run إلى ملف HTML تفاعلي مستقل يعمل بدون الحاجة لسيرفر أو قاعدة بيانات.

## 🚀 السكربت الجديد

### `reign_flashback_bull_run_canvas_export.py`

**الوظيفة:** يقوم بتشغيل محاكاة كاملة لفترة Bull Run، ثم يصدر النتائج كملف HTML مستقل يحتوي على:
- 📈 رسم بياني تفاعلي للشموع (KLineCharts Pro)
- 💰 علامات الصفقات المنفذة
- ⚖️ قرارات المجلس القضائي
- 📊 مقاييس الأداء (PnL, Equity, etc.)

**المخرج:** `reports/flashback/bull_run_canvas_[timestamp].html`

## 🛠️ كيفية التشغيل

```cmd
cmd /d /c python scripts/reign_flashback_bull_run_canvas_export.py
```

## 🔬 التقنية المستخدمة

### 1. حقن البيانات (Data Injection)
السكربت يحول البيانات إلى متغيرات JavaScript:
```javascript
const SOVEREIGN_CANDLE_DATA = [...];  // بيانات الشموع
const SOVEREIGN_TRADE_EVENTS = [...]; // الصفقات المنفذة
const SOVEREIGN_JUDGMENTS = [...];    // قرارات القضاة
const SOVEREIGN_METRICS = {...};      // مقاييس الأداء
```

### 2. استبدال Datafeed
يتم استبدال `SovereignDatafeed` الذي يعتمد على API بنسخة محلية:
```javascript
class SovereignDatafeed {
    async getHistoryKLineData() {
        return SOVEREIGN_CANDLE_DATA; // قراءة من البيانات المحقونة
    }
}
```

### 3. تعطيل الاشتراكات
يتم تعطيل الاشتراكات الحية (WebSocket/Polling) لأن الملف مستقل:
```javascript
subscribe() { /* disabled */ }
unsubscribe() { /* disabled */ }
```

## ✅ المزايا

- ✅ **محمول تماماً** - يمكن نقل الملف لأي جهاز وفتحه مباشرة
- ✅ **لا اعتماديات** - لا حاجة لسيرفر أو قاعدة بيانات أو اتصال إنترنت (بعد التحميل الأول للمكتبات)
- ✅ **تفاعلي** - يحتفظ بكل مزايا Canvas Pro (Zoom, Pan, Tooltips)
- ✅ **آمن** - لا يمس الملف الأصلي `canvas_pro.html`

## 📦 المخرجات

عند تشغيل السكربت، ستحصل على:
1. ملف HTML في `reports/flashback/bull_run_canvas_[timestamp].html`
2. ملخص في Terminal يوضح:
   - الرصيد النهائي
   - الأرباح/الخسائر
   - عدد الصفقات المنفذة

## 🔍 الفرق بين السكربتات

| السكربت | المخرج | الاستخدام |
|:---|:---|:---|
| `reign_flashback_bull_run_visual_audit.py` | Plotly HTML (Static) | تقرير بصري ثابت |
| `reign_flashback_bull_run_canvas_export.py` | Canvas Pro HTML (Interactive) | تقرير تفاعلي محمول |

---
**تاريخ الإنشاء:** 2026-02-10  
**الحالة:** ✅ جاهز للاستخدام
</div>
