<div dir="rtl">

# 📚 توثيق محركات Flashback V5

**التاريخ:** 2026-02-05  
**الإصدار:** V5 Sovereign Edition  
**المطور:** ArenaFlows Sovereign Team

---

## 📋 جدول المحتويات

1. [نظرة عامة](#نظرة-عامة)
2. [reign_flashback_v5.py](#reign_flashback_v5py)
3. [reign_flashback_sovereign_V5_output_html_chart.py](#reign_flashback_sovereign_v5_output_html_chartpy)
4. [المقارنة بين النسختين](#المقارنة-بين-النسختين)
5. [دليل الاستخدام](#دليل-الاستخدام)
6. [الأمثلة](#الأمثلة)
7. [استكشاف الأخطاء](#استكشاف-الأخطاء)

---

## 🎯 نظرة عامة

**Flashback V5** هو محرك محاكاة تداول فائق السرعة مصمم لاختبار استراتيجيات التداول على بيانات تاريخية. يتميز بـ:

### ✨ المميزات الرئيسية

- ⚡ **سرعة فائقة**: محرك `SwingMACD_Sovereign` أسرع 21 مرة من الإصدار السابق
- 🧠 **ذكاء متقدم**: استخدام `Judge_Sovereign_SwingMACD` مع تأكيد متعدد الإشارات
- 📊 **تصور تفاعلي**: رسوم بيانية HTML تفاعلية مع Plotly
- 🎯 **دقة عالية**: تتبع الثقة والتباعدات والموجات
- 🔄 **مرونة الفترات**: اختيار فترات محددة أو جاهزة

### 🏗️ البنية المعمارية

```
┌─────────────────────────────────────────┐
│         Flashback V5 Engine             │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐   ┌───────────────┐  │
│  │ Replay Engine│──▶│ Message Bus   │  │
│  └──────────────┘   └───────────────┘  │
│         │                   │           │
│         ▼                   ▼           │
│  ┌──────────────┐   ┌───────────────┐  │
│  │ Judge Council│──▶│ Sovereign Gate│  │
│  └──────────────┘   └───────────────┘  │
│         │                   │           │
│         ▼                   ▼           │
│  ┌──────────────┐   ┌───────────────┐  │
│  │SwingMACD Eng │   │  Simulator    │  │
│  └──────────────┘   └───────────────┘  │
│                                         │
└─────────────────────────────────────────┘
```

---

## 📄 reign_flashback_v5.py

### 🎯 الغرض

محرك محاكاة سريع للاختبار الخلفي (Backtesting) مع تقارير JSON مفصلة.

### 📦 المكونات الأساسية

#### 1. **التهيئة الأولية**

```python
TIME_WARP_SPEED = 10000  # سرعة المحاكاة (100x أسرع من V3)
bus = MessageBus()
karma = KarmaLedger()
reaper = VisualReaper(symbol="BTCUSDT")
```

#### 2. **تحميل القضاة**

```python
# تحميل Judge_Sovereign_SwingMACD
sovereign_judge_name = "Judge_Sovereign_SwingMACD"
judges = [j for j in all_judges if j.name == sovereign_judge_name]

# Fallback إلى Trinity إذا لم يتوفر
if not judges:
    trinity_names = ["Judge_Sovereign_Radar", 
                     "Judge_Sovereign_Geometry", 
                     "Judge_Sovereign_Quality"]
    judges = [j for j in all_judges if j.name in trinity_names]
```

#### 3. **إعدادات المحاكاة**

```python
start_date = datetime(2026, 1, 24, 0, 0, 0)
total_samples = 1000  # عدد الشموع

await replay.start_warp(
    speed=TIME_WARP_SPEED,
    start_date=start_date,
    max_candles=total_samples
)
```

#### 4. **التقارير المُنتجة**

- **تقرير مفصل**: `docs/REPORTS/flashback_v5_sovereign_TIMESTAMP.json`
- **ملخص**: `docs/REPORTS/flashback_v5_summary_TIMESTAMP.json`

### 📊 هيكل التقرير

```json
{
  "version": "V5_Sovereign",
  "timestamp": "20260205_032840",
  "configuration": {
    "symbol": "BTCUSDT",
    "timeframe": "5m",
    "start_date": "2026-01-24T00:00:00",
    "total_candles": 1000,
    "warp_speed": 10000,
    "judges": ["Judge_Sovereign_SwingMACD"]
  },
  "results": {
    "candles_processed": 1000,
    "signals": {
      "LONG": 15,
      "SHORT": 12,
      "EXIT": 8,
      "WAIT": 965
    },
    "initial_balance": 3000.0,
    "final_balance": 3150.50,
    "pnl": 150.50,
    "pnl_percentage": 5.02
  }
}
```

### 🚀 الاستخدام

```bash
python scripts/reign_flashback_v5.py
```

---

## 📊 reign_flashback_sovereign_V5_output_html_chart.py

### 🎯 الغرض

محرك محاكاة مع **رسوم بيانية تفاعلية HTML** لتحليل بصري متقدم.

### ✨ المميزات الإضافية

1. **رسم بياني تفاعلي** مع Plotly
2. **3 لوحات منفصلة**:
   - 📈 السعر والصفقات
   - 📊 الحجم
   - 🎯 مستوى الثقة
3. **علامات تجارية محسّنة** مع ألوان الثقة
4. **تكبير وتحريك** تفاعلي

### 📅 تكوين الفترة الزمنية

#### **الخيار 1: فترات جاهزة**

```python
# اختر واحدة فقط (أزل # من السطر)
# PERIOD = "6h"      # آخر 6 ساعات
# PERIOD = "24h"     # آخر 24 ساعة (يوم واحد)
PERIOD = "72h"     # آخر 3 أيام ✅
# PERIOD = "168h"    # آخر 7 أيام
# PERIOD = "all"     # كل البيانات المتاحة
```

#### **الخيار 2: فترة محددة**

```python
from datetime import datetime
START_DATE = datetime(2026, 1, 20, 0, 0)  # من
END_DATE = datetime(2026, 1, 22, 0, 0)    # إلى
PERIOD = None  # اجعلها None
```

### 📊 مكونات الرسم البياني

#### 1. **لوحة السعر والصفقات**

```python
# شموع يابانية
fig.add_trace(go.Candlestick(
    x=df['time'],
    open=df['open'],
    high=df['high'],
    low=df['low'],
    close=df['close'],
    increasing_line_color='#26a69a',  # أخضر
    decreasing_line_color='#ef5350'   # أحمر
))

# علامات الصفقات
for trade in final_trades:
    color = '#26a69a' if trade['action'] == 'BUY' else '#ef5350'
    symbol = 'triangle-up' if trade['action'] == 'BUY' else 'triangle-down'
```

#### 2. **لوحة الحجم**

```python
# أعمدة الحجم بألوان الشموع
colors = ['#ef5350' if open >= close else '#26a69a' 
          for open, close in zip(df['open'], df['close'])]
```

#### 3. **لوحة الثقة**

```python
# خط الثقة مع ألوان الاتجاه
colors_conf = []
for direction in judgment_df['direction']:
    if direction == 'LONG':
        colors_conf.append('#26a69a')  # أخضر
    elif direction == 'SHORT':
        colors_conf.append('#ef5350')  # أحمر
    else:
        colors_conf.append('#888888')  # رمادي
```

### 📁 المخرجات

- **ملف HTML**: `sovereign_story_v5_TIMESTAMP.html`
- **موقع الحفظ**: المجلد الحالي
- **حجم الملف**: ~500KB - 2MB (حسب البيانات)

### 🚀 الاستخدام

```bash
python scripts/reign_flashback_sovereign_V5_output_html_chart.py
```

ثم افتح الملف الناتج في المتصفح:
```bash
# Windows
start sovereign_story_v5_TIMESTAMP.html

# Linux/Mac
open sovereign_story_v5_TIMESTAMP.html
```

---

## ⚖️ المقارنة بين النسختين

| الميزة | reign_flashback_v5.py | reign_flashback_sovereign_V5_output_html_chart.py |
|--------|----------------------|--------------------------------------------------|
| **السرعة** | ⚡⚡⚡ (10000x) | ⚡⚡ (100x) |
| **الرسوم البيانية** | ❌ | ✅ HTML تفاعلي |
| **التقارير** | ✅ JSON | ✅ JSON + HTML |
| **تتبع الثقة** | ✅ | ✅ + رسم بياني |
| **حجم المخرجات** | صغير (~50KB) | متوسط (~1MB) |
| **الاستخدام الأمثل** | اختبار سريع | تحليل بصري |
| **تكوين الفترة** | ثابت في الكود | مرن (presets + custom) |

### 🎯 متى تستخدم أيهما؟

#### استخدم `reign_flashback_v5.py` عندما:
- ✅ تريد **سرعة قصوى**
- ✅ تحتاج **اختبار كميات كبيرة** من البيانات
- ✅ تريد **تقارير JSON** فقط
- ✅ تقوم بـ **اختبارات متكررة**

#### استخدم `reign_flashback_sovereign_V5_output_html_chart.py` عندما:
- ✅ تريد **تحليل بصري** للنتائج
- ✅ تحتاج **رؤية الصفقات** على الرسم البياني
- ✅ تريد **مشاركة النتائج** مع الآخرين
- ✅ تحتاج **تتبع الثقة** بصرياً

---

## 📖 دليل الاستخدام

### 🔧 المتطلبات

```bash
# تثبيت المكتبات المطلوبة
pip install plotly pandas tqdm
```

### 🚀 التشغيل السريع

#### 1. **اختبار سريع (V5 عادي)**

```bash
cd D:\SovereignCanvas\arenaflows_v2_city
python scripts/reign_flashback_v5.py
```

#### 2. **اختبار مع رسم بياني**

```bash
python scripts/reign_flashback_sovereign_V5_output_html_chart.py
```

### ⚙️ التخصيص

#### **تغيير الفترة الزمنية (HTML Version)**

افتح `reign_flashback_sovereign_V5_output_html_chart.py` وعدّل:

```python
# السطر ~167
PERIOD = "168h"  # غيّر إلى الفترة المطلوبة
```

#### **تغيير تاريخ البداية (V5 عادي)**

افتح `reign_flashback_v5.py` وعدّل:

```python
# السطر ~144
start_date = datetime(2026, 1, 20, 0, 0, 0)  # غيّر التاريخ
total_samples = 2000  # غيّر عدد الشموع
```

#### **تغيير السرعة**

```python
# V5 عادي (السطر ~46)
TIME_WARP_SPEED = 10000  # زد أو قلل

# HTML Version (السطر ~212)
await replay.start_warp(start_date=start_date, speed=100)  # غيّر speed
```

---

## 💡 الأمثلة

### مثال 1: اختبار أسبوع كامل

```python
# في reign_flashback_sovereign_V5_output_html_chart.py
PERIOD = "168h"  # 7 أيام
```

**النتيجة المتوقعة:**
- ~2000 شمعة
- وقت التنفيذ: ~30-60 ثانية
- حجم HTML: ~1.5MB

### مثال 2: اختبار فترة محددة (أزمة السوق)

```python
from datetime import datetime
START_DATE = datetime(2026, 1, 15, 0, 0)  # بداية الأزمة
END_DATE = datetime(2026, 1, 18, 0, 0)    # نهاية الأزمة
PERIOD = None
```

### مثال 3: اختبار كل البيانات المتاحة

```python
PERIOD = "all"  # ~14 يوم
```

**تحذير:** قد يستغرق 2-3 دقائق!

---

## 🔍 استكشاف الأخطاء

### ❌ خطأ: `AttributeError: 'str' object has no attribute 'get'`

**السبب:** `council.last_judgment` يعيد string بدلاً من dict

**الحل:** تم إصلاحه في الإصدار الحالي باستخدام `council.last_votes`

### ❌ خطأ: `'SovereignExchange' object has no attribute 'balance'`

**السبب:** استخدام `simulator.balance` بدلاً من `simulator.balances`

**الحل:**
```python
# خطأ
final_balance = simulator.balance

# صحيح
final_balance = simulator.balances.get('USDT', 3000.0)
```

### ❌ خطأ: `No data available in replay engine!`

**السبب:** لم يتم تحميل البيانات

**الحل:**
```python
# تأكد من استدعاء setup قبل الاستخدام
await replay.setup()
```

### ⚠️ تحذير: `0 trades executed`

**السبب:** القاضي صارم جداً أو الفترة قصيرة

**الحل:**
1. زد الفترة الزمنية: `PERIOD = "168h"`
2. أو استخدم فترة أكثر تقلباً

### 🐌 بطء في التنفيذ

**الأسباب المحتملة:**
1. فترة طويلة جداً (`PERIOD = "all"`)
2. سرعة منخفضة (`speed=10`)

**الحل:**
```python
# زد السرعة
await replay.start_warp(start_date=start_date, speed=1000)

# أو قلل الفترة
PERIOD = "72h"
```

---

## 📚 المراجع

### الملفات ذات الصلة

- [`SwingMACD_Sovereign.py`](file:///D:/SovereignCanvas/arenaflows_v2_city/src/lab/SwingMACD_Sovereign.py) - المحرك الأساسي
- [`Judge_Sovereign_SwingMACD.py`](file:///D:/SovereignCanvas/arenaflows_v2_city/src/strategies/Judge_Sovereign_SwingMACD.py) - القاضي السيادي
- [`SovereignReplay_Vector.py`](file:///D:/SovereignCanvas/arenaflows_v2_city/src/agents/SovereignReplay_Vector.py) - محرك إعادة التشغيل

### التوثيق الإضافي

- [SwingMACD_Sovereign_Docs.md](file:///C:/Users/XPRISTO/.gemini/antigravity/brain/2929f820-d4a8-47f5-a078-64a8e4d59faa/SwingMACD_Sovereign_Docs.md)
- [Judge_SwingMACD_Guide.md](file:///C:/Users/XPRISTO/.gemini/antigravity/brain/2929f820-d4a8-47f5-a078-64a8e4d59faa/Judge_SwingMACD_Guide.md)
- [Flashback_V5_HTML_Guide.md](file:///C:/Users/XPRISTO/.gemini/antigravity/brain/2929f820-d4a8-47f5-a078-64a8e4d59faa/Flashback_V5_HTML_Guide.md)

---

## 🎓 الخلاصة

**Flashback V5** يوفر:
- ⚡ **سرعة فائقة** للاختبار الخلفي
- 🧠 **ذكاء متقدم** مع SwingMACD Sovereign
- 📊 **تصور تفاعلي** للنتائج
- 🔄 **مرونة كاملة** في الإعدادات

**الاستخدام الموصى به:**
1. استخدم **V5 عادي** للاختبارات السريعة
2. استخدم **HTML Version** للتحليل البصري
3. قارن النتائج بين الفترات المختلفة
4. شارك الرسوم البيانية HTML مع الفريق

---

**آخر تحديث:** 2026-02-05  
**الإصدار:** 1.0  
**الحالة:** ✅ مستقر ومُختبر

</div>
