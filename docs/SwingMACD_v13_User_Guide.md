# 📘 دليل المستخدم - SwingMACD v13

## 🎯 نظرة عامة

SwingMACD v13 هو أقوى نسخة حتى الآن، يجمع بين:
- تحليل MACD التقليدي
- كشف موجات إليوت **بقواعد صارمة**
- نظام ثقة شامل
- توقع الموجات القادمة

---

## 🚀 البدء السريع

### التثبيت

```bash
pip install pandas pandas-ta numpy numba
```

### الاستخدام الأساسي

```python
from swingmacd_v13_complete import SwingMACD_v13
import pandas as pd

# تحميل بياناتك
df = pd.read_csv('your_data.csv')  # يجب أن يحتوي على: close, high, low

# إنشاء المحلل
analyzer = SwingMACD_v13()

# تشغيل التحليل
results = analyzer.calculate(df)

# عرض آخر نتيجة
last = results[-1]
print(f"Pattern: {last['elliott_wave']['pattern']}")
print(f"Wave: {last['elliott_wave']['current_wave']}")
print(f"Confidence: {last['elliott_wave']['overall_confidence']['level']}")
```

---

## 🌊 فهم تحليل موجات إليوت

### 1️⃣ الأنماط المكتشفة

#### **IMPULSE (موجة دافعة)**
```
نمط 5 موجات: 1-2-3-4-5

القواعد الثلاث الأساسية:
✓ الموجة 2 لا تتجاوز بداية الموجة 1
✓ الموجة 3 ليست الأقصر (عادة الأطول)
✓ الموجة 4 لا تتداخل مع الموجة 1

الخصائص المثالية:
• الموجة 2: تصحيح 38-62%
• الموجة 3: امتداد 161.8%
• الموجة 4: تصحيح 23-38%
• الموجة 5: 61.8-100% من الموجة 1
```

**مثال:**
```python
if last['elliott_wave']['pattern'] == 'IMPULSE':
    print("موجة دافعة - توقع استمرار الاتجاه")
    
    # التحقق من الموجة الحالية
    current = last['elliott_wave']['current_wave']
    if 'Wave 3' in current:
        print("⚡ موجة 3 - أقوى موجة!")
    elif 'Wave 5' in current:
        print("⚠️ موجة 5 - قد تنتهي قريباً")
```

#### **CORRECTIVE (موجة تصحيحية)**
```
نمط 3 موجات: A-B-C

الأنواع الفرعية:
• ZIGZAG: الموجة B < 90% من A
• FLAT: الموجة B = 90-105% من A

الخصائص:
• الموجة B: تصحيح 50-79%
• الموجة C: امتداد 100-161.8% من A
```

**مثال:**
```python
if last['elliott_wave']['pattern'] == 'CORRECTIVE':
    print("موجة تصحيحية - انتظر نهاية C")
    
    subtype = last['elliott_wave'].get('validation_details', {}).get('subtype')
    if subtype == 'ZIGZAG':
        print("تصحيح حاد - توقع انعكاس سريع")
```

#### **COMPLEX (نمط معقد)**
```
لا يتطابق مع الأنماط القياسية

قد يكون:
• نمط قطري (diagonal)
• مثلث (triangle)
• موجة ممتدة (extended)
• نمط غير مكتمل
```

---

### 2️⃣ درجات الموجات

| الدرجة | المدة | الاستخدام |
|--------|-------|----------|
| **SUBMICRO** | < 2 ساعة | Scalping |
| **MICRO** | 2-24 ساعة | Day Trading |
| **SUBMINUETTE** | 1-5 أيام | Swing Trading |
| **MINUETTE** | 5-13 يوم | Swing Trading |
| **MINUTE** | 13-34 يوم | Position Trading |
| **MINOR** | 1-3 شهر | Medium Term |
| **INTERMEDIATE** | 3-8 شهر | Long Term |

**مثال:**
```python
degree = last['elliott_wave']['wave_degree']

if degree in ['SUBMICRO', 'MICRO']:
    print("موجة قصيرة - للتداول اليومي")
elif degree in ['MINOR', 'INTERMEDIATE']:
    print("موجة متوسطة/طويلة - للاستثمار")
```

---

### 3️⃣ نظام الثقة

#### مستويات الثقة:

```python
confidence = last['elliott_wave']['overall_confidence']

if confidence['level'] == 'VERY_HIGH':
    print("🟢 ثقة عالية جداً (80%+) - إشارة قوية")
elif confidence['level'] == 'HIGH':
    print("🟢 ثقة عالية (65-80%) - إشارة جيدة")
elif confidence['level'] == 'MEDIUM':
    print("🟡 ثقة متوسطة (50-65%) - تحقق من مؤشرات أخرى")
elif confidence['level'] == 'LOW':
    print("🔴 ثقة منخفضة (35-50%) - انتظر تأكيد")
else:
    print("🔴 ثقة منخفضة جداً (<35%) - تجاهل")
```

#### مكونات الثقة:

```python
scores = confidence['component_scores']

print(f"توافق القواعد: {scores['rules_validation']:.1f}%")
print(f"نسب فيبوناتشي: {scores['fibonacci_alignment']:.1f}%")
print(f"تأكيد الزخم: {scores['momentum_confirmation']:.1f}%")
print(f"تأكيد الحجم: {scores['volume_confirmation']:.1f}%")
print(f"وضوح النمط: {scores['pattern_clarity']:.1f}%")
```

---

## 🎯 التوقعات والأهداف

### قراءة توقع الموجة القادمة

```python
if 'next_wave_target' in last['elliott_wave']:
    target = last['elliott_wave']['next_wave_target']
    
    print(f"\n🎯 توقع {target['wave']}:")
    print(f"الاتجاه: {target['direction']}")
    print(f"من السعر: ${target['base_price']:.2f}")
    print(f"\nالأهداف:")
    
    for t in target['targets']:
        print(f"  {t['ratio']}x → ${t['price']:.2f} ({t['probability']})")
```

**مثال الخرج:**
```
🎯 توقع Wave 5:
الاتجاه: UP
من السعر: $120.50

الأهداف:
  0.618x → $125.30 (MEDIUM)
  1.0x → $128.50 (HIGH)
  1.618x → $133.20 (MEDIUM)
```

### استخدام الأهداف في التداول

```python
target = last['elliott_wave']['next_wave_target']

if target['direction'] == 'UP':
    # حساب نقاط الدخول والخروج
    entry = target['base_price']
    
    # الهدف الأول (احتمال عالي)
    tp1 = [t['price'] for t in target['targets'] if t['probability'] == 'HIGH'][0]
    
    # الهدف الثاني
    tp2 = target['targets'][-1]['price']
    
    # وقف الخسارة (تحت آخر سوينج منخفض)
    stop_loss = entry * 0.97  # مثال: 3%
    
    print(f"الدخول: ${entry:.2f}")
    print(f"الهدف 1: ${tp1:.2f} (احتمال عالي)")
    print(f"الهدف 2: ${tp2:.2f} (امتداد)")
    print(f"وقف الخسارة: ${stop_loss:.2f}")
    
    # حساب نسبة المخاطرة/المكافأة
    risk = entry - stop_loss
    reward = tp1 - entry
    ratio = reward / risk if risk > 0 else 0
    
    print(f"نسبة R/R: 1:{ratio:.2f}")
```

---

## 📐 نسب فيبوناتشي

### فهم التطابقات

```python
if 'fibonacci_confluence' in last['elliott_wave']:
    fibs = last['elliott_wave']['fibonacci_confluence']
    
    for fib in fibs:
        print(f"\n📐 {fib['wave']} ({fib['type']}):")
        print(f"   النسبة المستهدفة: {fib['target_ratio']}")
        print(f"   النسبة الفعلية: {fib['actual_ratio']}")
        print(f"   الانحراف: {fib['deviation']}")
        print(f"   الثقة: {fib['confidence']}")
```

**تفسير:**

| النسبة | المعنى | القوة |
|--------|--------|-------|
| **0.382** | تصحيح خفيف | متوسط |
| **0.5** | تصحيح معتدل | قوي |
| **0.618** | تصحيح عميق (النسبة الذهبية) | قوي جداً |
| **1.618** | امتداد قياسي | قوي جداً |
| **2.618** | امتداد كبير | قوي |

### استخدام الفيبوناتشي في القرارات

```python
# البحث عن تطابقات عالية الثقة
high_conf_fibs = [
    f for f in last['elliott_wave']['fibonacci_confluence']
    if f['confidence'] == 'HIGH'
]

if len(high_conf_fibs) >= 2:
    print("🟢 تطابقات فيبوناتشي قوية - إشارة موثوقة")
elif len(high_conf_fibs) == 1:
    print("🟡 تطابق فيبوناتشي واحد - تحقق من مؤشرات أخرى")
else:
    print("🔴 لا توجد تطابقات قوية - حذر")
```

---

## 📊 حالة السوق

### المتغيرات المتاحة

```python
state = last['market_state']

# الاتجاه
trend = state['trend']  # BULLISH / BEARISH
trend_strength = state['trend_strength_pct']  # 0-100

# نية السوق
intent = state['market_intent']
# STRONG_TREND, TREND_CONTINUATION, DEEP_CORRECTION,
# CORRECTION, RANGE, CONSOLIDATION, TRANSITION

# الزخم
momentum = state['momentum']  # STRONG / WEAK / NEUTRAL
momentum_score = state['momentum_score']  # 0.0-1.0

# الاختلافات
divergence = state['divergence']
# NONE, BEARISH_DIVERGENCE, BULLISH_DIVERGENCE
```

### استخدامها في القرارات

```python
# فلتر قوي للإشارات
def is_valid_signal(elliott, state):
    """
    تحقق من صحة الإشارة
    """
    checks = []
    
    # 1. ثقة عالية في النمط
    if elliott['overall_confidence']['level'] in ['HIGH', 'VERY_HIGH']:
        checks.append(True)
    else:
        checks.append(False)
    
    # 2. توافق الاتجاه
    if elliott['direction'] == state['trend']:
        checks.append(True)
    else:
        checks.append(False)
    
    # 3. زخم قوي
    if state['momentum'] == 'STRONG':
        checks.append(True)
    else:
        checks.append(False)
    
    # 4. لا يوجد اختلاف سلبي
    if (elliott['direction'] == 'BULLISH' and 
        state['divergence'] != 'BEARISH_DIVERGENCE'):
        checks.append(True)
    elif (elliott['direction'] == 'BEARISH' and 
          state['divergence'] != 'BULLISH_DIVERGENCE'):
        checks.append(True)
    else:
        checks.append(False)
    
    # النتيجة: 3+ شروط يجب أن تتحقق
    return sum(checks) >= 3

# الاستخدام
if is_valid_signal(last['elliott_wave'], last['market_state']):
    print("✅ إشارة صالحة - يمكن التداول")
else:
    print("❌ إشارة ضعيفة - انتظر")
```

---

## ⚙️ الإعدادات المتقدمة

### تخصيص إعدادات MACD

```python
# للتداول قصير المدى (Scalping)
analyzer_scalp = SwingMACD_v13(fast=8, slow=17, signal=9)

# الإعدادات الافتراضية (Swing Trading)
analyzer_swing = SwingMACD_v13(fast=12, slow=26, signal=9)

# للتداول طويل المدى (Position)
analyzer_position = SwingMACD_v13(fast=19, slow=39, signal=9)
```

### استخدام السياق (Context)

```python
# تحليل إطار زمني أعلى
df_daily = load_daily_data()
analyzer_daily = SwingMACD_v13()
daily_results = analyzer_daily.calculate(df_daily)

# استخدام السياق للإطار الأقل
context = {
    'higher_timeframe_degree': daily_results[-1]['elliott_wave']['wave_degree']
}

# تحليل إطار زمني أقل
df_hourly = load_hourly_data()
hourly_results = analyzer.calculate(df_hourly, context=context)

# الآن ستكون درجة الموجة الساعية متسقة مع اليومية
```

---

## 🎓 أمثلة عملية

### مثال 1: فلتر إشارات كامل

```python
def analyze_trading_signal(df):
    """
    تحليل شامل وإعطاء إشارة تداول
    """
    analyzer = SwingMACD_v13()
    results = analyzer.calculate(df)
    
    if not results or 'elliott_wave' not in results[-1]:
        return {"signal": "WAIT", "reason": "No Elliott pattern"}
    
    ew = results[-1]['elliott_wave']
    state = results[-1]['market_state']
    
    # معايير الدخول
    score = 0
    max_score = 5
    reasons = []
    
    # 1. الثقة العامة
    if ew['overall_confidence']['level'] in ['HIGH', 'VERY_HIGH']:
        score += 1
        reasons.append("✓ High confidence pattern")
    
    # 2. النمط المناسب
    if ew['pattern'] == 'IMPULSE' and 'Wave 3' in ew['current_wave']:
        score += 2
        reasons.append("✓ Wave 3 impulse (strongest wave)")
    elif ew['pattern'] == 'IMPULSE':
        score += 1
        reasons.append("✓ Impulse pattern")
    
    # 3. توافق الزخم
    if state['momentum'] == 'STRONG' and state['market_intent'] == 'STRONG_TREND':
        score += 1
        reasons.append("✓ Strong momentum confirmed")
    
    # 4. نسب فيبوناتشي
    if len(ew.get('fibonacci_confluence', [])) >= 2:
        score += 1
        reasons.append("✓ Multiple Fibonacci confluences")
    
    # القرار
    if score >= 4:
        signal = "STRONG_BUY" if ew['direction'] == 'BULLISH' else "STRONG_SELL"
    elif score >= 3:
        signal = "BUY" if ew['direction'] == 'BULLISH' else "SELL"
    else:
        signal = "WAIT"
        reasons.append("⚠ Not enough confirmation")
    
    return {
        "signal": signal,
        "score": f"{score}/{max_score}",
        "direction": ew['direction'],
        "wave": ew['current_wave'],
        "confidence": ew['overall_confidence']['level'],
        "reasons": reasons,
        "targets": ew.get('next_wave_target', {}).get('targets', [])
    }

# الاستخدام
signal = analyze_trading_signal(df)
print(f"Signal: {signal['signal']}")
print(f"Score: {signal['score']}")
for reason in signal['reasons']:
    print(f"  {reason}")
```

### مثال 2: تتبع الموجات المباشر

```python
def track_elliott_waves(df, lookback=50):
    """
    تتبع تطور الموجات
    """
    analyzer = SwingMACD_v13()
    
    history = []
    for i in range(lookback, len(df)):
        df_slice = df.iloc[:i]
        results = analyzer.calculate(df_slice)
        
        if results and 'elliott_wave' in results[-1]:
            ew = results[-1]['elliott_wave']
            history.append({
                'index': i,
                'price': df.iloc[i]['close'],
                'wave': ew['current_wave'],
                'pattern': ew['pattern'],
                'confidence': ew['pattern_confidence']
            })
    
    # تحليل التغييرات
    print("\n🌊 تاريخ الموجات:")
    current_wave = None
    for h in history[-20:]:  # آخر 20
        if h['wave'] != current_wave:
            print(f"  [{h['index']}] ${h['price']:.2f} - {h['wave']} "
                  f"({h['pattern']}, {h['confidence']}%)")
            current_wave = h['wave']
    
    return history
```

### مثال 3: حساب المخاطر والعائد

```python
def calculate_risk_reward(last_result, risk_pct=0.03):
    """
    حساب نسبة المخاطرة/العائد
    """
    if 'next_wave_target' not in last_result['elliott_wave']:
        return None
    
    target = last_result['elliott_wave']['next_wave_target']
    entry_price = target['base_price']
    
    # وقف الخسارة
    if target['direction'] == 'UP':
        stop_loss = entry_price * (1 - risk_pct)
        take_profit = [t['price'] for t in target['targets']]
    else:
        stop_loss = entry_price * (1 + risk_pct)
        take_profit = [t['price'] for t in target['targets']]
    
    risk = abs(entry_price - stop_loss)
    
    results = []
    for tp in take_profit:
        reward = abs(tp - entry_price)
        rr_ratio = reward / risk if risk > 0 else 0
        
        results.append({
            'entry': entry_price,
            'stop_loss': stop_loss,
            'take_profit': tp,
            'risk': risk,
            'reward': reward,
            'rr_ratio': rr_ratio,
            'recommended': rr_ratio >= 2.0
        })
    
    return results

# الاستخدام
rr = calculate_risk_reward(results[-1])
if rr:
    for i, r in enumerate(rr, 1):
        print(f"\nTarget {i}:")
        print(f"  Entry: ${r['entry']:.2f}")
        print(f"  SL: ${r['stop_loss']:.2f}")
        print(f"  TP: ${r['take_profit']:.2f}")
        print(f"  R/R: 1:{r['rr_ratio']:.2f}")
        if r['recommended']:
            print(f"  ✅ Recommended (R/R >= 2:1)")
```

---

## ⚠️ تحذيرات مهمة

### 1. الثقة ليست ضمانة
```python
# حتى مع ثقة عالية، استخدم وقف الخسارة دائماً
if ew['overall_confidence']['level'] == 'VERY_HIGH':
    print("⚠️ ثقة عالية لا تعني نجاح مضمون")
    print("   استخدم وقف الخسارة دائماً")
```

### 2. الأنماط تتطور
```python
# الموجة "5" قد تصبح "3 ممتدة"
print("⚠️ الأنماط قد تتغير مع بيانات جديدة")
print("   راقب التحديثات باستمرار")
```

### 3. استخدم إطارات زمنية متعددة
```python
# لا تعتمد على إطار زمني واحد
print("⚠️ تحقق من 3 أطر زمنية على الأقل")
print("   اليومي، 4 ساعات، الساعي")
```

### 4. ليس للتداول الآلي المباشر
```python
print("⚠️ هذه أداة مساعدة للتحليل")
print("   ليست نظام تداول آلي")
print("   تحتاج تأكيد بشري")
```

---

## 📞 الدعم والمساعدة

### المشاكل الشائعة

**1. "لا يوجد نمط إليوت"**
```python
# الحل: تحقق من كمية البيانات
if len(df) < 100:
    print("⚠️ البيانات قليلة - حاول 200+ شمعة")
```

**2. "ثقة منخفضة دائماً"**
```python
# قد يكون السوق في نطاق عرضي
if state['market_intent'] == 'RANGE':
    print("ℹ️ السوق في نطاق - موجات إليوت أقل فعالية")
```

**3. "النمط يتغير كثيراً"**
```python
# طبيعي في الأطر الزمنية الصغيرة
# استخدم أطر زمنية أكبر للاستقرار
```

---

## 🎯 الخلاصة

### متى تستخدم SwingMACD v13؟

✅ **استخدمه:**
- لتحديد الموجات في الأسواق الترندية
- للحصول على أهداف سعرية محتملة
- لقياس قوة النمط
- كأداة إضافية في استراتيجيتك

❌ **لا تستخدمه:**
- كإشارة وحيدة للتداول
- في الأسواق العرضية المحدودة
- للتداول الآلي بدون مراقبة
- كبديل عن إدارة المخاطر

### النصيحة الذهبية

> **"موجات إليوت فن وعلم. استخدم v13 كأداة ذكية، لكن القرار النهائي يبقى لك."**

---

📊 **SwingMACD v13** - حيث يلتقي التحليل التقني بالذكاء الآلي
