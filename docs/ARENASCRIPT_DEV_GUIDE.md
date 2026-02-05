<div dir="rtl">

# 🏭 دليل مطور ArenaScript (ArenaScript Developer Guide)

**تاريخ التحديث:** 2026-01-18  
**الإصدار:** v6.2 (Sovereign Edition)

ArenaScript هي اللغة السيادية لكتابة الاستراتيجيات والمؤشرات والوكلاء بأسلوب مبسط وقوي، يتم تحويله تلقائياً إلى Python للعمل داخل النظام.

---

## 1. هيكل الاستراتيجية (Strategy Structure)

كل ملف `.arena` يجب أن يبدأ بتعريف الاستراتيجية وتحديد الفريمات المطلوبة.

```arenascript
Strategy "GoldenBeast"
Timeframe: 5m, 1h   // الفريمات المطلوبة (مهم جداً للتشغيل الحي)

// تعريف المتغيرات بأسلوب :=
rsi_val := ta.rsi(close, 14)
ema_fast := ta.ema(close, 9)

// منطق اتخاذ القرار
if rsi_val < 30 and ema_fast > close then
    intent({"action": "BUY", "confidence": 0.9, "basis": "Oversold"})
elif rsi_val > 70 then
    intent({"action": "SELL", "confidence": 0.9, "basis": "Overbought"})
else
    intent({"action": "WAIT", "basis": "Neutral"})
```

---

## 2. قواعد اللغة (Syntax Rules)

### 🔹 الوصول للبيانات (Data Access)
- `close`, `open`, `high`, `low`, `volume`: تعيد القيمة الحالية (للشمعة 0).
- `close[1]`: تعيد إغلاق الشمعة السابقة.
- `close[5]`: تعيد إغلاق الشمعة قبل 5 فترات.

### 🔹 المؤشرات الفنية (Technical Indicators)
يتم دعم جميع دوال `ta.` المتوفرة في النظام:
- `ta.rsi(source, period)`
- `ta.ema(source, period)`
- `ta.sma(source, period)`
- `ta.atr(period)`
...وغيرها.

### 🔹 التواصل مع الوكلاء (Inter-Agent Communication)
- `chronos.is_active()`: هل نحن في وقت التداول؟
- `court.get_testimony("WaveJudge")`: جلب رأي قاضي الموجة.
- `ai.ask("Question")`: سؤال الذكاء الاصطناعي (Sovereign AI).

### 🔹 إصدار النوايا (Intents)
استخدم دالة `intent()` لإرسال قرارك للمحكمة:
```arenascript
intent({
    "action": "BUY" | "SELL" | "WAIT",
    "symbol": "BTCUSDT",  // اختياري (يتم ملؤه تلقائياً)
    "confidence": 0.85,
    "basis": "شرح السبب هنا"
})
```

---

## 3. محركات التحليل السيادي (Sovereign Engines) - [HOT]

يمكنك الآن الوصول إلى أقوى محركات التحليل في النظام مباشرة:

### 👑 التحليل السيادي الشامل (`ta.sovereign_analysis`)
يستخدم محرك `SwingMACD_Sovereign` فائق السرعة لتحليل الاتجاه والموجات والثقة في آن واحد.

```arenascript
analysis := ta.sovereign_analysis()

// الخصائص المتاحة:
// analysis.trend          -> الاتجاه (BULLISH / BEARISH)
// analysis.market_intent  -> نية السوق (TREND_CONTINUATION / CORRECTION / RANGE)
// analysis.confidence     -> درجة الثقة (0.0 إلى 1.0)
// analysis.wave           -> نوع الموجة الحالية (IMPULSE / CORRECTION)

if analysis.trend == "BULLISH" and analysis.confidence > 0.8 then
    intent({"action": "BUY", "confidence": 0.9, "basis": "ثقة سيادية عالية"})
```

---

## 4. كيفية التحويل (Compilation)

بعد كتابة ملف الاستراتيجية في مجلد `src/strategies/`:

1. افتح الترمينال.
2. شغل المصنع:
   ```bash
   python scripts/compile_strats.py
   ```
3. ستجد الملف الناتج في `src/agents/strategy_<name>.py`.
4. النظام سيتعرف عليه تلقائياً عند التشغيل القادم.

---

## 4. ميزة الفريمات المتعددة (Multi-Timeframe) - [NEW]
يمكنك طلب فريمات متعددة في سطر واحد:
```arenascript
Timeframe: 1m, 15m, 4h
```
سيقوم `live_mission.py` بقراءة هذا السطر والاشتراك تلقائياً في بيانات 1 دقيقة، 15 دقيقة، و 4 ساعات من Binance من أجلك.

</div>
