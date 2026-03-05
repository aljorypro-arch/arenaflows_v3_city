<div dir="rtl">

# 🚨 فصل قواعد البيانات: Live vs Flashback

## ⚠️ المشكلة الحرجة

تم اكتشاف **خطأ تصميمي خطير**: جميع سكربتات Flashback (المحاكاة) كانت تستخدم **نفس الملفات** التي يستخدمها النظام الحي (Live):

### الملفات المشتركة (قبل الإصلاح):
```
data/karma_ledger.json           ← أوزان القضاة
data/court_live/sovereign_court.db  ← سجل القضايا
```

### 💥 الأضرار:
1. **تلوث الكارما**: نتائج المحاكاة تؤثر على أوزان القضاة في التداول الحقيقي
2. **خلط السجلات**: لا يمكن التمييز بين قضايا Live وقضايا Flashback
3. **قرارات خاطئة**: القضاة يتعلمون من بيانات وهمية (simulation) ويطبقونها على أموال حقيقية!

---

## ✅ الحل المطبق

### الملفات بعد الفصل:

#### للـ Live (التداول الحقيقي):
```
data/karma_ledger.json                    ← أوزان القضاة (Live فقط)
data/court_live/sovereign_court.db        ← سجل القضايا (Live فقط)
```

#### للـ Flashback (المحاكاة):
```
data/karma_ledger_flashback.json          ← أوزان القضاة (Flashback فقط)
data/court_flashback/flashback_v5.db      ← V5 HTML Chart
data/court_flashback/flashback_v5_main.db ← V5 Main
data/court_flashback/flashback_v4.db      ← V4
data/court_flashback/flashback_v3.db      ← V3
```

---

## 📝 الملفات المعدلة

### 1. [`reign_flashback_sovereign_V5_output_html_chart.py`](file:///d:/SovereignCanvas/arenaflows_v2_city/scripts/reign_flashback_sovereign_V5_output_html_chart.py)
```python
# قبل
karma = KarmaLedger()
recorder = JudicialRecorderDB()

# بعد
karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v5.db")
```

### 2. [`reign_flashback_v5.py`](file:///d:/SovereignCanvas/arenaflows_v2_city/scripts/reign_flashback_v5.py)
```python
karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v5_main.db")
```

### 3. [`reign_flashback_v4.py`](file:///d:/SovereignCanvas/arenaflows_v2_city/scripts/reign_flashback_v4.py)
```python
karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v4.db")
```

### 4. [`reign_flashback_v3.py`](file:///d:/SovereignCanvas/arenaflows_v2_city/scripts/reign_flashback_v3.py)
```python
karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v3.db")
```

---

## 🎯 النتيجة

### ✅ الآن:
- **Live يستخدم ملفاته الخاصة** - بيانات حقيقية فقط
- **Flashback يستخدم ملفاته الخاصة** - محاكاة معزولة تماماً
- **لا تلوث** - كل نظام مستقل

### ⚠️ ملاحظة مهمة:
- **`reign_sovereign_v3.py`** (Live) **لم يتم تعديله** - يستخدم المسارات الافتراضية
- جميع سكربتات Flashback الآن **معزولة تماماً**

---

## 📊 هيكل المجلدات

```
data/
├── karma_ledger.json              ← Live
├── karma_ledger_flashback.json    ← Flashback (جديد)
├── court_live/
│   └── sovereign_court.db         ← Live
└── court_flashback/               ← جديد
    ├── flashback_v5.db
    ├── flashback_v5_main.db
    ├── flashback_v4.db
    └── flashback_v3.db
```

---

## 🔒 الحماية المستقبلية

### قاعدة ذهبية:
> **أي سكربت Flashback يجب أن يستخدم مسارات منفصلة**

### مثال للسكربتات الجديدة:
```python
# ✅ صحيح
karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
recorder = JudicialRecorderDB(db_path="data/court_flashback/my_test.db")

# ❌ خطأ
karma = KarmaLedger()  # سيستخدم ملف Live!
recorder = JudicialRecorderDB()  # سيستخدم قاعدة بيانات Live!
```

---

## ✅ التحقق

للتأكد من الفصل:
```bash
# تشغيل Flashback
python scripts/reign_flashback_sovereign_V5_output_html_chart.py

# فحص الملفات
dir data\karma_ledger*.json
dir data\court_flashback\*.db
```

يجب أن ترى:
- `karma_ledger_flashback.json` يتم تحديثه
- `flashback_v5.db` يتم إنشاؤه/تحديثه
- `karma_ledger.json` (Live) **لا يتغير**

</div>
