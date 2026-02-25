<div dir="rtl">

# 🛡️🔒 ختم سيادي — Judge Sovereign V4 Supreme

> **الحالة: SEALED — ممنوع التعديل بموجب RULE-060**

---

## 📋 بيانات الملف

| الحقل | القيمة |
|---|---|
| **المسار** | `src/strategies/active/Judge_Sovereign_V4_Supreme.py` |
| **الحالة** | 🔒 SEALED |
| **الإصدار** | V4.5 Supreme — النسخة النهائية المعتمدة |
| **تاريخ الختم** | 2026-02-25 |
| **آخر commit** | `1300763` — 2026-02-18 04:05 |

---

## 🏆 النتائج المعتمدة

| المقياس | القيمة |
|---|---|
| **PnL** | +20.43% (+$1,021.63) |
| **الصفقات** | 12 صفقة |
| **Max Drawdown** | 4.82% |
| **Win Rate** | 66.7% (4W / 2L) |
| **الرصيد الابتدائي** | $5,000 |
| **الرصيد النهائي** | $6,021.63 |

---

## ⚙️ إعدادات التشغيل

| الإعداد | القيمة |
|---|---|
| **البيانات** | `data/flashback_data_15m.csv` — 1100 شمعة 15m |
| **Warmup** | 110 شمعة (ديناميكي) |
| **المحرك** | `SwingMACD_Sovereign_V4` |
| **التايمفريم** | 15m |
| **الرافعة** | 5x |
| **رأس المال/صفقة** | 20% من الرصيد |

---

## 🧠 منطق الدخول

### BULLISH (BUY):
1. **Rule A — Breakout**: السعر يكسر فوق Range High + (Volume Spike أو High Velocity)
2. **Rule B — Continuation**: حالة `ZIGZAG_BULL` خارج نطاق التجميع

### BEARISH (SELL):
1. **Rule A — Breakdown**: السعر يكسر تحت Range Low + (Volume Spike أو High Velocity)
2. **Rule B — Continuation**: حالة `ZIGZAG_BEAR` خارج نطاق التجميع

---

## 🛡️ منطق الخروج

| الحالة | منطق الخروج |
|---|---|
| **LONG** | السعر تحت آخر Swing Low، أو تأكيد LL |
| **SHORT** | السعر فوق آخر Swing High |

---

## 🚫 بروتوكول التعديل

> ⚠️ **أي تعديل يتطلب:**

1. ✍️ شرح المشكلة الكاملة كتابياً
2. 📊 تقرير Before/After Impact
3. 👑 موافقة سيادية صريحة (`قرار سيادي بالتعديل`)
4. 💾 نسخة احتياطية `.bac` قبل التعديل

---

## 📍 المرجع

- `RULE-060` — Absolute Locks
- `docs/PROTECTION_PROTOCOL.md`
- آخر snapshot: `1300763 | 🏛️ SOVEREIGN_SNAPSHOT V9.5`

</div>
