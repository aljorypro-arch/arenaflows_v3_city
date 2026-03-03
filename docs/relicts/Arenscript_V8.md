<div dir="rtl">

# 📘 ArenaScript V8: The Sovereign Language
**الإصدار:** 8.0 (Sovereign Edition)
**الحالة:** Production Ready
**التاريخ:** 2026-02-11

---

## 🌟 مقدمة
تُعد **ArenaScript V8** نقلة نوعية في لغة برمجة الاستراتيجيات الخاصة بـ ArenaFlows. تم إعادة تصميم المعمارية الداخلية بالكامل لتدعم ميزات لغات البرمجة الحديثة مع الحفاظ على "السيادة" والأمان الصارم.

### لماذا V8؟
- **كسر محدودية Regex:** لم تعد اللغة تعتمد فقط على استبدال النصوص، بل تفهم السياق (Context Aware).
- **أدوات المطور (DX):** دعم كامل للـ Debugging و Auto-complete.
- **الحوكمة الآلية:** الكود لا يمر إلا إذا كان يحترم الدستور.

---

## 🚀 الميزات الجديدة (Core Features)

### 1. نظام الماكرو (Macro System) 📝
القدرة على تعريف "قوالب كود" قابلة لإعادة الاستخدام لتقليل التكرار.

**مثال:**
```arenascript
// تعريف الماكرو
macro calc_rsi(src, len, limit):
    my_rsi := ta.rsi({src}, {len})
    is_over := my_rsi > {limit}

// استخدام الماكرو
calc_rsi(close, 14, 70)
if is_over:
    log("RSI Alert!")
```

### 2. نظام الاستيراد (Modular Imports) 📦
تقسيم الاستراتيجية إلى ملفات متعددة (مكتبات).

**مثال:**
```arenascript
// استيراد مكتبة الرياضيات
import math_lib

// استخدام دالة من المكتبة
res := math_lib.add(10, 20)
```
*يدعم الاستيراد من مجلدات `lib/` و `strategies/` و `indicators/`.*

### 3. الحلقات التكرارية (Loops) 🔄
دعم حلقات `for` للتكرار على القوائم أو النطاقات.

**مثال:**
```arenascript
// تكرار نطاق
for i in range(1, 5):
    log("Count: " + i)

// تكرار قائمة
prices := [100, 101, 102]
for p in prices:
    if p > 101:
        log("Price Break: " + p)
```

### 4. مطابقة الأنماط (Pattern Matching) 🔀
بديل قوي لجمل `if-else` المعقدة، مستوحى من Python 3.10 match/case.

**مثال:**
```arenascript
state := "BULLISH"

match state:
    case "BULLISH":
        verdict({"action": "BUY"})
    case "BEARISH":
        verdict({"action": "SELL"})
    case _ if rsi > 90:
        verdict({"action": "PANIC_SELL"})
```

### 5. محسن الكود (Code Optimizer) ⚡
يقوم المترجم تلقائياً بتحسين الكود قبل تنفيذه (مثل حساب الثوابت مسبقاً).
*مثال:* `x := 10 + 20` تتحول تلقائياً إلى `x := 30` في الكود النهائي.

---

## 🛠️ أدوات المطور (Developer Tools)

### 1. المصحح التفاعلي (Interactive Debugger) 🐞
أداة تسمح لك بإيقاف تنفيذ الاستراتيجية وفحص المتغيرات لحظياً.

**أوامر التحكم:**
- `n` (Next): تنفيذ السطر التالي.
- `c` (Continue): استكمال التشغيل.
- `p <var>` (Print): عرض قيمة متغير.
- `b <line>` (Breakpoint): وضع نقطة توقف.

**التشغيل:**
```bash
python src/tools/debugger/run_debugger.py MyStrategy
```

### 2. خادم اللغة (LSP) 📡
نواة ذكية تتكامل مع المحررات (مثل VS Code) لتوفير:
- **Auto-complete:** اقتراح دوال `ta.*` و `wave.*`.
- **Diagnostics:** اكتشاف الأخطاء لحظياً أثناء الكتابة.

---

## 👮 الحوكمة والأمان (Governance)

تم دمج **Constitutional Guard** داخل المترجم لضمان الالتزام بالقوانين السيادية:

| القانون | الوصف | العقوبة |
| :--- | :--- | :--- |
| **Rule-021** | يمنع استخدام `print()` ويفرض `log()`. | 🛑 منع التجميع (Compile Error) |
| **Rule-050** | يجب أن تنتهي الاستراتيجية بـ `verdict(...)`. | 🛑 منع التجميع |
| **Security** | يمنع `exec`, `eval`, `import os`. | 🛑 منع التجميع |

---

## 📂 هيكلية التجميع (Pipeline)

عندما تقوم بتشغيل كود ArenaScript V8، يمر بالمراحل التالية:

1.  **Rule Check:** فحص القوانين (Rule Engine).
2.  **Import Resolve:** جلب المكتبات المستوردة.
3.  **Macro Expand:** فك الماكروهات.
4.  **Loop/Match Parsing:** تحويل الهياكل الجديدة إلى بايثون.
5.  **Function Parsing:** معالجة الدوال.
6.  **Code Optimization:** تحسين الأداء.
7.  **Transpilation:** التحويل النهائي إلى Python Class.
8.  **Execution:** التشغيل داخل `BaseAgent`.

---

</div>
