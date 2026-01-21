<div dir="rtl">

# 🎯 دليل الالتزام السريع

**للمطورين الجدد:** اقرأ هذا أولاً قبل كتابة أي كود يتعامل مع البيانات التاريخية.

---

## ✅ افعل

```python
# ✅ استخدم المكونات السيادية
from src.agents.replay_agent_v2 import SovereignReplay
from src.data.data_vault import DataVault

vault = DataVault()
replay = SovereignReplay(name="Test", bus=bus, symbol="BTCUSDT", timeframe="5m", data_vault=vault)
```

---

## ❌ لا تفعل

```python
# ❌ لا تنشئ ملف جديد
# File: replay_agent_v3.py  ← محظور!

# ❌ لا تقرأ من Parquet مباشرة
df = pd.read_parquet("data.parquet")  ← محظور!

# ❌ لا تنشئ كلاس جديد للبيانات
class MyCustomReplay:  ← محظور!
```

---

## 📚 المراجع

- **المرسوم الكامل:** `SOVEREIGN_DATA_DECREE.md`
- **دليل الاستخدام:** `DATA_SYSTEM_README.md`
- **سكربت الاختبار:** `../test_data_system.py`

---

**القاعدة:** استخدم الموجود، لا تنشئ جديد.

</div>
