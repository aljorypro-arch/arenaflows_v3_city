<div dir="rtl">

# 🏛️ نظام البيانات التاريخية السيادي

نظام متكامل لتحميل وإدارة البيانات التاريخية من Binance، مع إمكانية تجميع البيانات لأطر زمنية مختلفة والتكامل مع نظام السفر الزمني (Time Warp).

## 📁 الهيكل

```
arenaflows_v2_city/
├── scripts/
│   └── download_historical_data.py    # سكربت تحميل البيانات
├── src/
│   ├── data/
│   │   └── data_vault.py              # خزينة البيانات (DataVault)
│   └── agents/
│       └── replay_agent_v2.py         # وكيل إعادة البث المحدث
├── data/
│   └── parquet_db/                    # قاعدة بيانات Parquet
│       ├── BTCUSDT_1m.parquet
│       └── ETHUSDT_1m.parquet
└── test_data_system.py                # سكربت الاختبار
```

## 🚀 البدء السريع

### 1️⃣ تثبيت المتطلبات

```bash
pip install python-binance pyarrow pandas
```

### 2️⃣ تحميل البيانات التاريخية

```bash
cd D:\SovereignCanvas\arenaflows_v2_city
python scripts/download_historical_data.py
```

هذا السكربت سيقوم بـ:
- تحميل بيانات **1 دقيقة** لـ **BTCUSDT** و **ETHUSDT**
- الفترة: **7 أيام** من الآن
- حفظ البيانات في `data/parquet_db/`

### 3️⃣ اختبار النظام

```bash
python test_data_system.py
```

## 📊 استخدام DataVault

### مثال بسيط

```python
from src.data.data_vault import DataVault

# إنشاء خزينة البيانات
vault = DataVault()

# الحصول على بيانات 1 دقيقة
df_1m = vault.get_data("BTCUSDT", timeframe="1m")

# الحصول على بيانات 5 دقائق (تجميع تلقائي)
df_5m = vault.get_data("BTCUSDT", timeframe="5m")

# الحصول على بيانات 1 ساعة
df_1h = vault.get_data("BTCUSDT", timeframe="1h")
```

### الأطر الزمنية المدعومة

| الإطار | الوصف |
|--------|-------|
| `1m` | 1 دقيقة |
| `5m` | 5 دقائق |
| `15m` | 15 دقيقة |
| `1h` | 1 ساعة |
| `4h` | 4 ساعات |
| `1d` | يوم |
| `1w` | أسبوع |
| `1M` | شهر |

### تصفية حسب التاريخ

```python
from datetime import datetime, timedelta

# الحصول على بيانات آخر 3 أيام فقط
end_date = datetime.now()
start_date = end_date - timedelta(days=3)

df = vault.get_data(
    symbol="BTCUSDT",
    timeframe="15m",
    start_date=start_date,
    end_date=end_date
)
```

## 🎬 استخدام SovereignReplay

### مثال كامل

```python
import asyncio
from src.core.bus import MessageBus
from src.data.data_vault import DataVault
from src.agents.replay_agent_v2 import SovereignReplay

async def run_simulation():
    # إنشاء ناقل الرسائل
    bus = MessageBus()
    await bus.start()
    
    # إنشاء خزينة البيانات
    vault = DataVault()
    
    # إنشاء وكيل إعادة البث
    replay = SovereignReplay(
        name="HistoricalReplay",
        bus=bus,
        symbol="BTCUSDT",
        timeframe="5m",  # استخدام 5 دقائق
        data_vault=vault
    )
    
    await replay.setup()
    
    # بدء السفر الزمني
    await replay.start_warp(
        speed=100,        # 100 شمعة في الثانية
        max_candles=1000  # الحد الأقصى 1000 شمعة
    )
    
    await bus.stop()

asyncio.run(run_simulation())
```

## 🔧 تخصيص سكربت التحميل

يمكنك تعديل `scripts/download_historical_data.py` لتحميل:

### إضافة عملات جديدة

```python
symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT"]
```

### تغيير الفترة الزمنية

```python
days_back = 30  # تحميل 30 يوم بدلاً من 7
```

### تحميل أطر زمنية مختلفة

```python
# تحميل بيانات 5 دقائق مباشرة من Binance
df = downloader.download_symbol_data(
    symbol="BTCUSDT",
    interval="5m",  # بدلاً من 1m
    days_back=7
)
```

## 📈 معلومات البيانات

```python
vault = DataVault()

# الحصول على معلومات رمز معين
info = vault.get_data_info("BTCUSDT")
print(info)
```

الناتج:
```python
{
    'symbol': 'BTCUSDT',
    'total_candles': 10080,
    'start_date': Timestamp('2026-01-11 10:28:00'),
    'end_date': Timestamp('2026-01-18 10:28:00'),
    'duration_days': 7,
    'available_timeframes': ['1m', '5m', '15m', '1h', '4h', '1d', '1w', '1M']
}
```

## 🎯 حالات الاستخدام

### 1. محاكاة تاريخية سريعة

```python
# محاكاة أسبوع كامل في دقائق
await replay.start_warp(speed=500, max_candles=10080)
```

### 2. اختبار استراتيجية على فترة محددة

```python
from datetime import datetime

# اختبار على يوم محدد
start = datetime(2026, 1, 15, 0, 0, 0)
end = datetime(2026, 1, 15, 23, 59, 59)

await replay.start_warp(
    speed=100,
    start_date=start,
    end_date=end
)
```

### 3. مقارنة أطر زمنية مختلفة

```python
# الحصول على نفس الفترة بأطر مختلفة
df_1m = vault.get_data("BTCUSDT", "1m")
df_5m = vault.get_data("BTCUSDT", "5m")
df_1h = vault.get_data("BTCUSDT", "1h")

# المقارنة
print(f"1m: {len(df_1m)} شمعة")
print(f"5m: {len(df_5m)} شمعة")
print(f"1h: {len(df_1h)} شمعة")
```

## 🛠️ استكشاف الأخطاء

### خطأ: "الملف غير موجود"

```bash
# قم بتشغيل سكربت التحميل أولاً
python scripts/download_historical_data.py
```

### خطأ: "إطار زمني غير مدعوم"

تأكد من استخدام أحد الأطر المدعومة:
`1m`, `5m`, `15m`, `1h`, `4h`, `1d`, `1w`, `1M`

### بطء في التحميل

- تقليل `days_back` في سكربت التحميل
- استخدام أطر زمنية أكبر (5m بدلاً من 1m)

## 📝 ملاحظات مهمة

1. **الذاكرة المؤقتة**: DataVault يحفظ البيانات في الذاكرة لتسريع الوصول
2. **التجميع التلقائي**: يتم تجميع البيانات من 1m إلى أي إطار زمني آخر تلقائياً
3. **التوافق**: النظام متوافق تماماً مع `SovereignReplay` الحالي
4. **الأداء**: استخدام Parquet يوفر سرعة عالية وحجم ملف صغير

## 🎉 الخلاصة

النظام الآن جاهز للاستخدام! يمكنك:
- ✅ تحميل بيانات تاريخية من Binance
- ✅ تجميع البيانات لأي إطار زمني
- ✅ استخدام البيانات في المحاكاة التاريخية
- ✅ اختبار الاستراتيجيات على بيانات حقيقية

</div>
