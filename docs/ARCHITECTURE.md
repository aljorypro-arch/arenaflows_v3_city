<div dir="rtl">

# 🏛️ البنية المعمارية لـ ArenaFlows V2 City

**تاريخ التحديث:** 2026-01-27  
**الإصدار:** Sovereign V3

---

## 📁 خريطة المجلدات الرئيسية:

```
arenaflows_v2_city/
├── 📜 scripts/               ← نقاط الإطلاق والأدوات
│   └── reign_sovereign_v3.py ← ⭐ نقطة الإطلاق الرئيسية
├── 📦 src/
│   ├── core/                 ← القلب النابض
│   │   ├── bus.py            ← ناقل الرسائل (MessageBus)
│   │   └── scheduler.py      ← الجدولة الزمنية
│   ├── court/                ← المحكمة السيادية
│   │   ├── council.py        ← مجلس الحكمة
│   │   ├── karma_ledger.py   ← سجل الكارما والأوزان
│   │   ├── position_manager.py ← مدير المراكز الافتراضية
│   │   ├── judicial_db.py    ← قاعدة البيانات (SQLite)
│   │   └── judge_loader.py   ← محمل القضاة الديناميكي
│   ├── agents/               ← الوكلاء التنفيذيون
│   │   ├── binance_executor_v3.py ← منفذ الأوامر
│   │   ├── binance_live.py   ← مصدر الأسعار الحية
│   │   └── chronos_v3.py     ← بوابة الوقت (London/NY)
│   ├── strategies/           ← القضاة والاستراتيجيات
│   │   ├── Judge_Sovereign_Math.py ← ⭐ القاضي الرياضي (نشط)
│   │   └── codeArena/        ← ملفات ArenaScript (.arena)
│   └── lab/                  ← أدوات الاختبار والتحليل
│       ├── theater.py        ← لوحة القيادة (Streamlit)
│       ├── SwingWaves_v2.py  ← محلل الموجات
│       └── forge/            ← محاكي المعارك
├── 📊 data/
│   └── karma_ledger.json     ← سجل الأصوات والأوزان
├── 📝 logs/
│   └── reign_v3.log          ← سجل العمليات
└── 🗄️ sovereign_court.db     ← أرشيف الجلسات (SQLite)
```

---

## 🔄 تدفق البيانات (Data Flow):

```
┌─────────────┐
│   Binance   │
│   (الأسعار)  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│  BinanceLive    │  ← يجلب OHLCV كل دقيقة
│  (مصدر البيانات) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   MessageBus    │  ← ينشر الأحداث للمشتركين
│   (ناقل الرسائل) │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌───────┐  ┌─────────────┐
│Chronos│  │ SwingWaves  │  ← تحليل الموجات
└───┬───┘  └──────┬──────┘
    │             │
    └──────┬──────┘
           ▼
┌─────────────────────┐
│   CouncilSession    │  ← كل 5 دقائق
│   (مجلس الحكمة)      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Judge_Sovereign_   │  ← يصوت LONG/SHORT/WAIT
│       Math          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   KarmaLedger       │  ← يسجل الصوت + يحاسب لاحقاً
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ BinanceExecutorV3   │  ← ينفذ الأمر (إذا BUY/SELL)
└─────────────────────┘
```

---

## 📋 الملفات الرئيسية وأدوارها:

### 🚀 نقطة الإطلاق:
| الملف | الدور |
|-------|------|
| `scripts/reign_sovereign_v3.py` | يبدأ كل شيء، يربط المكونات |

### ⚖️ المحكمة:
| الملف | الدور |
|-------|------|
| `src/court/council.py` | يعقد الجلسات، يجمع الأصوات |
| `src/court/karma_ledger.py` | يتتبع أوزان القضاة ويحاسبهم |
| `src/court/position_manager.py` | يحول التوصيات لمراكز افتراضية |
| `src/court/judge_loader.py` | يحمل القضاة من `strategies/` |

### 🤖 الوكلاء:
| الملف | الدور |
|-------|------|
| `src/agents/binance_live.py` | يجلب الأسعار من Binance |
| `src/agents/binance_executor_v3.py` | ينفذ أوامر البيع/الشراء |
| `src/agents/chronos_v3.py` | يحدد أوقات التداول المسموحة |

### 📐 القضاة:
| الملف | الدور |
|-------|------|
| `src/strategies/Judge_Sovereign_Math.py` | ⭐ القاضي الرياضي (النشط حالياً) |

### 🧪 المختبر:
| الملف | الدور |
|-------|------|
| `src/lab/theater.py` | لوحة القيادة المرئية |
| `src/lab/SwingWaves_v2.py` | تحليل موجات إليوت |
| `src/lab/forge/battleV3/` | محاكي المعارك |

---

## 🔧 كيفية التشغيل:

### التشغيل الأساسي:
```bash
cd D:\SovereignCanvas\arenaflows_v2_city
python scripts/reign_sovereign_v3.py
```

### لوحة القيادة:
```bash
streamlit run src/lab/theater.py
```

### ترجمة ArenaScript:
```bash
python scripts/compile_strats.py
```

---

## 📊 قواعد البيانات:

| الملف | النوع | المحتوى |
|-------|------|---------|
| `data/karma_ledger.json` | JSON | أوزان القضاة + الأصوات المعلقة |
| `sovereign_court.db` | SQLite | تاريخ الجلسات والقرارات |

---

## 🎭 لغة ArenaScript:

لغة مبسطة لكتابة الاستراتيجيات:
```arenascript
Strategy "MyJudge"
Timeframe: 5m

rsi_val := ta.rsi(close, 14)

if rsi_val < 30 then
    intent({"action": "BUY", "confidence": 0.9})
```

**الملفات:** `src/strategies/codeArena/*.arena`  
**المترجم:** `scripts/compile_strats.py`

</div>
