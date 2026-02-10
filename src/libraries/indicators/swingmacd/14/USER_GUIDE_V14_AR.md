# 🌊 دليل المستخدم - SwingMACD v14 Sovereign Edition
(النسخة السيادية)

## 📋 نظرة عامة

**SwingMACD v14 Sovereign** هو النسخة المعتمدة سيادياً لمؤشر تحليل موجات إليوت المتطور. تم إعادة بنائه بالكامل ليمتثل لقوانين **Sovereign Decree**، مع الحفاظ على الدقة المستهدفة **85%+**.

### ✨ الميزات السيادية الجديدة (Sovereign Features)

#### 1️⃣ **الامتثال الكامل للقوانين (Decree Compliant)**
- **Type Safety**: استخدام صارم لـ Type Hints لضمان استقرار الكود.
- **وثائق عربية**: توثيق كامل (Docstrings) باللغة العربية داخل الكود.
- **Logging System**: استبدال الطباعة العشوائية بنظام تسجيل (Logging) مركزي تحت `ArenaFlows`.

#### 2️⃣ **التكوين المركزي (Sovereign Configuration)**
- جميع الثوابت والأرقام السحرية (Magic Numbers) تم استخراجها إلى `SovereignConfig`.
- سهولة في تعديل نسب فيبوناتشي وقواعد التحليل من مكان واحد.

#### 3️⃣ **تحليل الموجات الكسورية (Fractal Analysis)**
- تحليل متعدد المستويات للموجات
- كل موجة دافعة تحتوي على 5 موجات فرعية
- كل موجة تصحيحية تحتوي على 3 موجات فرعية

#### 4️⃣ **كشف الامتدادات (Extension Detection)**
- تحديد تلقائي للموجة الممتدة (1, 3, أو 5)
- تحليل الموجات الفرعية للموجة الممتدة
- حساب نسبة الامتداد بدقة باستخدام `SovereignConfig`.

#### 5️⃣ **نظام الثقة الذكي**
- تقييم شامل من 5 معايير:
  - توافق القواعد (35%)
  - نسب فيبوناتشي (25%)
  - التناوب (15%)
  - الزخم (15%)
  - الحجم (10%)
- تصنيف: VERY_LOW → LOW → MEDIUM → HIGH → VERY_HIGH

---

## 🚀 البدء السريع

### التثبيت

```python
# لا حاجة لتثبيت مكتبات إضافية
# المؤشر يعمل مع pandas و numpy ومكتبات بايثون القياسية
```

### الاستخدام الأساسي

```python
import pandas as pd
import logging
# استيراد النسخة السيادية
from swingmacd_v14_sovereign import SwingMACD_v14_Sovereign, CONFIG

# ضبط التسجيل (اختياري لرؤية التفاصيل)
logging.basicConfig(level=logging.INFO)

# تحميل البيانات
df = pd.read_csv('your_data.csv', parse_dates=['date'], index_col='date')
# يجب أن يحتوي على: open, high, low, close, volume

# إنشاء المؤشر
indicator = SwingMACD_v14_Sovereign(
    fast_length=12,
    slow_length=26,
    signal_length=9,
    swing_sensitivity=0.15,
    min_swing_size=CONFIG.MIN_SWING_SIZE # استخدام التكوين السيادي
)

# الحساب
result_df = indicator.calculate(df)

# الوصول للنتائج
last_row = result_df.iloc[-1]

print(f"النمط: {last_row['ew_pattern']}")
print(f"الموجة الحالية: {last_row['ew_current_wave']}")
print(f"الدرجة: {last_row['ew_degree']}")
print(f"الثقة: {last_row['ew_confidence']}%")
print(f"المستوى: {last_row['ew_confidence_level']}")
```

---

## 📊 فهم المخرجات

### الحقول الرئيسية

| الحقل | الوصف | القيم الممكنة |
|------|-------|---------------|
| `ew_pattern` | نوع النمط | IMPULSE, CORRECTIVE, COMPLEX, DEVELOPING |
| `ew_current_wave` | الموجة الحالية | Wave 1-5, Wave A-C, Unknown |
| `ew_degree` | درجة الموجة | SUBMICRO...SUPERCYCLE |
| `ew_confidence` | درجة الثقة | 0-100 |
| `ew_confidence_level` | مستوى الثقة | VERY_LOW...VERY_HIGH |
| `ew_extended_wave` | الموجة الممتدة | wave_1, wave_3, wave_5, None |
| `ew_diagonal` | قطري؟ | Yes, No |
| `ew_triangle` | مثلث؟ | Yes, No |
| `ew_relabel_action` | إجراء إعادة الترقيم | KEEP, RELABEL, WAIT, ANALYZE |
| `ew_total_swings` | عدد السوينجات | عدد صحيح |

---

## 🎯 سيناريوهات الاستخدام

### 1️⃣ **تأكيد الاتجاه**

```python
if last_row['ew_pattern'] == 'IMPULSE' and last_row['ew_confidence'] >= 80:
    if 'Wave 3' in last_row['ew_current_wave']:
        logging.info("⚠️ نحن في الموجة 3 - أقوى موجة!")
        logging.info("✅ فرصة ممتازة للدخول مع الاتجاه")
```

### 2️⃣ **توقع الانعكاس**

```python
if last_row['ew_pattern'] == 'IMPULSE':
    if 'Wave 5 Complete' in last_row['ew_current_wave']:
        logging.warning("⚠️ الموجة 5 اكتملت - انعكاس محتمل!")
        
    if last_row['ew_diagonal'] == 'Yes':
        logging.info("🔺 نمط قطري - احتمالية انعكاس عالية")
```

### 3️⃣ **إدارة المخاطر الذكية**

```python
confidence = last_row['ew_confidence']

if confidence >= CONFIG.CONFIDENCE_THRESHOLD_HIGH: # استخدام الثوابت
    risk_pct = 1.0  # مخاطرة عالية
    logging.info("🟢 ثقة عالية جداً - يمكن زيادة حجم المركز")
    
elif confidence >= 70:
    risk_pct = 0.75
    logging.info("🟡 ثقة جيدة - حجم متوسط")
    
else:
    risk_pct = 0.25
    logging.info("🔴 ثقة منخفضة - حذر شديد")
```

---

## 🔧 ضبط المعاملات (Sovereign Config)

يمكنك الآن الوصول إلى التكوين المركزي عبر `CONFIG`:

```python
from swingmacd_v14_sovereign import CONFIG

# طباعة الإعدادات الافتراضية
print(f"الحد الأدنى للسوينج: {CONFIG.MIN_SWING_SIZE}")
print(f"نسبة الامتداد المطلوبة: {CONFIG.FIB_1_618}")
```

### توصيات حسب الإطار الزمني

| الإطار الزمني | swing_sensitivity | min_swing_size | ملاحظات |
|---------------|------------------|----------------|---------|
| 1m - 5m | 0.20 - 0.25 | 0.8 - 1.0 | ضوضاء عالية |
| 15m - 1h | 0.15 - 0.20 | 0.5 - 0.8 | متوازن |
| 4h - 1D | 0.10 - 0.15 | 0.3 - 0.5 | واضح |
| 1W+ | 0.08 - 0.12 | 0.2 - 0.4 | طويل الأجل |

---

## 📈 مثال عملي كامل

```python
import pandas as pd
import logging
from swingmacd_v14_sovereign import SwingMACD_v14_Sovereign

# ضبط السجل
logging.basicConfig(format='%(levelname)s: %(message)s', level=logging.INFO)
logger = logging.getLogger("TradingBot")

class ElliottWaveTradingSystem:
    def __init__(self):
        self.indicator = SwingMACD_v14_Sovereign(
            swing_sensitivity=0.15,
            min_swing_size=0.5
        )
    
    def analyze(self, df):
        """تحليل وإصدار إشارات"""
        result = self.indicator.calculate(df)
        last = result.iloc[-1]
        
        self._log_status(last)
        return last
    
    def _log_status(self, data):
        """تسجيل الحالة باستخدام logger"""
        logger.info(f"النمط الحالي: {data['ew_pattern']}")
        logger.info(f"الموجة: {data['ew_current_wave']} (ثقة: {data['ew_confidence']}%)")

# الاستخدام
# df = load_data(...)
system = ElliottWaveTradingSystem()
# result = system.analyze(df)
```

---

## ⚠️ التحذيرات والقيود

### 1️⃣ **قوانين السيادة (Sovereign Rules)**
- **ممنوع التعديل** على ملف `swingmacd_v14_sovereign.py` مباشرة إلا عبر بروتوكول التعديل.
- **الاختبارات**: يجب تشغيل ملف الاختبارات `tests/test_swingmacd_v14_sovereign.py` بعد أي تحديث.

### 2️⃣ **البيانات المطلوبة**
- **الحد الأدنى**: 50 شمعة
- **الأمثل**: 200+ شمعة

---

## 📝 ملاحظات الإصدار

### v14.0 Sovereign - فبراير 2026

#### ✨ التحول للنسخة السيادية
- إعادة كتابة الكود للامتثال للمعايير الصارمة.
- إضافة اختبارات وحدة (Unit Tests) شاملة.
- توثيق كامل باللغة العربية.

#### 🔧 التحسينات
- استقرار أعلى بفضل Type Hints.
- سهولة الصيانة بفضل المركزية في التكوين.

---

## 🎉 الخلاصة

**SwingMACD v14 Sovereign** هو الآن **المعيار الذهبي** للتحليل الموجي في النظام. يجمع بين قوة التحليل الرياضي وصرامة الهندسة البرمجية.

**تداول آمن! 🌊📈**
