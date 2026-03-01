<div dir="rtl">

# 🏛️ المرسوم السيادي: معايير البيانات التاريخية

**رقم المرسوم:** SOVEREIGN-DECREE-001  
**التاريخ:** 2026-01-18  
**الحالة:** نافذ وملزم  

---

## 📜 المادة الأولى: مبدأ السيادة

> **"لا يُنشأ ملف جديد للتعامل مع البيانات التاريخية. النظام السيادي يعتمد على مكونات موحدة ومعتمدة."**

---

## 🎯 المادة الثانية: المكونات السيادية المعتمدة

### 1️⃣ **وكيل إعادة البث الرسمي**

**الملف المعتمد:**
```
src/agents/replay_agent_v2.py
```

**الحالة:** ✅ المكون الرسمي الوحيد لإعادة بث البيانات التاريخية

**الاستخدام الإلزامي:**
```python
from src.agents.replay_agent_v2 import SovereignReplay
from src.data.data_vault import DataVault

# الطريقة السيادية الوحيدة المعتمدة
vault = DataVault()
replay = SovereignReplay(
    name="HistoricalReplay",
    bus=bus,
    symbol="BTCUSDT",
    timeframe="5m",
    data_vault=vault
)
```

### 2️⃣ **خزينة البيانات الرسمية**

**الملف المعتمد:**
```
src/data/data_vault.py
```

**الحالة:** ✅ المصدر الوحيد المعتمد لسحب البيانات التاريخية

**الاستخدام الإلزامي:**
```python
from src.data.data_vault import DataVault

# الطريقة السيادية الوحيدة لسحب البيانات
vault = DataVault()
data = vault.get_data(symbol="BTCUSDT", timeframe="1h")
```

---

## ❌ المادة الثالثة: المحظورات السيادية

### **يُحظر تماماً:**

1. ❌ إنشاء ملف جديد باسم `replay_agent_v3.py` أو أي نسخة أخرى
2. ❌ إنشاء كلاس جديد لإعادة البث خارج `replay_agent_v2.py`
3. ❌ القراءة المباشرة من ملفات Parquet دون استخدام `DataVault`
4. ❌ استخدام `replay_agent.py` (القديم) في المشاريع الجديدة
5. ❌ إنشاء نظام بيانات بديل أو موازي

### **الاستثناءات:**

- ✅ يُسمح بتعديل `replay_agent_v2.py` نفسه لإضافة ميزات جديدة
- ✅ يُسمح بتوسيع `DataVault` بوظائف إضافية
- ✅ يُسمح باستخدام `replay_agent.py` فقط للبيانات الضخمة (> 1M شمعة) مع توثيق السبب

---

## 📋 المادة الرابعة: بروتوكول التطوير السيادي

### **عند الحاجة لميزة جديدة:**

#### ✅ **الطريقة الصحيحة:**
```python
# تعديل الملف الموجود
# File: src/agents/replay_agent_v2.py

class SovereignReplay(BaseAgent):
    # إضافة الميزة الجديدة هنا
    async def new_feature(self):
        pass
```

#### ❌ **الطريقة الممنوعة:**
```python
# إنشاء ملف جديد - محظور!
# File: src/agents/replay_agent_v3.py  ❌

class NewReplay(BaseAgent):
    pass
```

---

## 🔧 المادة الخامسة: معايير الاستخدام

### **1. في المشاريع الجديدة**

```python
# ✅ الطريقة السيادية المعتمدة
from src.agents.replay_agent_v2 import SovereignReplay
from src.data.data_vault import DataVault

async def run_mission():
    vault = DataVault()
    replay = SovereignReplay(
        name="Mission",
        bus=bus,
        symbol="BTCUSDT",
        timeframe="5m",
        data_vault=vault
    )
    await replay.setup()
    await replay.start_warp(speed=100)
```

### **2. عند تغيير الرمز أو الإطار الزمني**

```python
# ✅ لا تنشئ ملف جديد - غيّر المعاملات فقط
replay_btc = SovereignReplay(name="BTC", bus=bus, symbol="BTCUSDT", timeframe="1h")
replay_eth = SovereignReplay(name="ETH", bus=bus, symbol="ETHUSDT", timeframe="15m")
```

### **3. عند الحاجة لبيانات مخصصة**

```python
# ✅ استخدم DataVault مباشرة
vault = DataVault()
custom_data = vault.get_data(
    symbol="BTCUSDT",
    timeframe="1h",
    start_date=datetime(2026, 1, 1),
    end_date=datetime(2026, 1, 7)
)
```

---

## 📊 المادة السادسة: هيكل المشروع السيادي

```
arenaflows_v2_city/
├── src/
│   ├── agents/
│   │   ├── replay_agent_v2.py    ✅ المكون الرسمي الوحيد
│   │   └── replay_agent.py       ⚠️ للحالات الاستثنائية فقط
│   └── data/
│       └── data_vault.py         ✅ المحرك السيادي الشامل (تحميل + إدارة + تصدير)
├── data/
│   └── parquet_db/               ✅ قاعدة البيانات السيادية
└── scripts/                      ⚠️ تم دمج الأدوات المنفصلة في DataVault
```

---

## 🎓 المادة السابعة: التدريب والتوثيق

### **الوثائق الرسمية:**

1. **دليل الاستخدام:** `docs/DATA_SYSTEM_README.md`
2. **المرسوم السيادي:** `docs/SOVEREIGN_DATA_DECREE.md` (هذا الملف)
3. **سكربت الاختبار:** `test_data_system.py`

### **التدريب الإلزامي:**

كل مطور يجب أن:
- ✅ يقرأ هذا المرسوم كاملاً
- ✅ يفهم الفرق بين V1 و V2
- ✅ يلتزم بعدم إنشاء ملفات جديدة
- ✅ يستخدم المكونات السيادية المعتمدة فقط

---

## ⚖️ المادة الثامنة: العقوبات

### **في حالة المخالفة:**

1. **إنشاء ملف جديد للبيانات التاريخية:**
   - ❌ رفض الكود فوراً
   - ❌ إلزام المطور بإعادة الكتابة باستخدام المكونات السيادية

2. **القراءة المباشرة من Parquet:**
   - ⚠️ تحذير رسمي
   - ⚠️ طلب تعديل الكود لاستخدام DataVault

3. **استخدام replay_agent.py في مشروع جديد:**
   - ⚠️ طلب توضيح السبب
   - ⚠️ إذا لم يكن السبب مقنعاً، يُطلب التعديل

---

## 🔄 المادة التاسعة: التحديثات المستقبلية

### **بروتوكول التطوير:**

1. **إضافة ميزة جديدة:**
   ```python
   # تعديل replay_agent_v2.py مباشرة
   # توثيق التغيير في CHANGELOG
   # تحديث DATA_SYSTEM_README.md
   ```

2. **تحسين الأداء:**
   ```python
   # تحسين DataVault أو replay_agent_v2.py
   # لا تنشئ ملف جديد
   ```

3. **إصلاح خطأ:**
   ```python
   # إصلاح الملف الموجود
   # توثيق الإصلاح
   ```

---

## 📌 المادة العاشرة: الخلاصة السيادية

### **القاعدة الذهبية:**

> **"مكون واحد لكل وظيفة. لا تكرار، لا تشتت، لا فوضى."**

### **المكونات السيادية الثلاثة:**

1. **`data_vault.py`** - المحرك الشامل (تحميل Sync، إدارة Vault، وتصدير Export)
2. **`replay_agent_v2.py`** - لإعادة البث التاريخي

### **المبدأ الأساسي:**

```
استخدم الموجود → طوّر الموجود → لا تنشئ جديد
```

---

## ✍️ التوقيع السيادي

**صادر عن:** النظام السيادي ArenaFlows  
**التاريخ:** 2026-01-18  
**المرجع:** SOVEREIGN-DECREE-001  

**الحالة:** ✅ نافذ وملزم لجميع المشاريع الحالية والمستقبلية

---

## 📞 الاستفسارات

في حالة الحاجة لتوضيح أو استثناء:
- راجع `docs/DATA_SYSTEM_README.md`
- اختبر باستخدام `test_data_system.py`
- استشر هذا المرسوم

---

**🏛️ السيادة للنظام، والنظام للسيادة**

</div>
