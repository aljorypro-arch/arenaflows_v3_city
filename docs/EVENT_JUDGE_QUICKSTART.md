<div dir="rtl">

# 📘 دليل بناء قاضي Event-Driven (Quick Start Guide)

**للمطورين:** إذا تريد بناء قاضي جديد يستفيد من Event System، اتبع هذا الدليل.

---

## ⚡ Quick Start (5 دقائق)

### 1️⃣ **أنشئ ملف القاضي:**

```bash
# في src/strategies/active/
touch src/strategies/active/Judge_MyEventJudge.py
```

### 2️⃣ **استخدم Template:**

```python
from src.core.agent import BaseAgent
from typing import Dict, Any, Optional

class Judge_MyEventJudge(BaseAgent):
    """قاضي مُدرك للأحداث"""
    
    def __init__(self, name: str, bus: Any, weight: float = 5.0):
        super().__init__(name, bus)
        self.weight = weight
        self.required_timeframes = ["15m"]
    
    async def setup(self):
        self.engine.enable_indicator("rsi")
    
    async def get_verdict(
        self, 
        prices: Dict[str, float], 
        position: Optional[Dict] = None,
        trigger_reason: Optional[Dict] = None  # ← المفتاح!
    ) -> Dict[str, Any]:
        
        # تحقق من trigger_reason
        if not trigger_reason:
            return {"direction": "WAIT", "confidence": 0.1}
        
        event_type = trigger_reason.get("primary_event_type")
        
        # منطقك هنا
        if event_type == "SWING_LOW":
            return {"direction": "BUY", "confidence": 0.9}
        elif event_type == "SWING_HIGH":
            return {"direction": "SELL", "confidence": 0.9}
        
        return {"direction": "WAIT", "confidence": 0.5}
```

### 3️⃣ **أضفه لـ reign_sovereign_v3_event.py:**

```python
# في scripts/reign_sovereign_v3_event.py (line ~128):

target_judges_names = [
    "Judge_Sovereign_Fusion",
    "Judge_MyEventJudge"  # ← أضف هنا
]
```

### 4️⃣ **اختبر:**

```bash
python scripts/reign_sovereign_v3_event.py
```

---

## 📊 trigger_reason Structure:

```python
{
    "primary_event_type": "SWING_HIGH" | "SWING_LOW",
    "total_events_pending": 3,
    "time_since_first_event": 12.5,  # دقائق
    "triggering_event": {
        "type": "SWING_LOW",
        "symbol": "BTCUSDT",
        "price": 95234.50,
        "timestamp": "2026-02-11T11:30:00"
    }
}
```

---

##  أمثلة Strategies:

### **Strategy 1: Swing Breakout**
```python
if event_type == "SWING_LOW" and current_price > event_price * 1.02:
    return {"direction": "BUY", "confidence": 0.95}
```

### **Strategy 2: Mean Reversion**
```python
if event_type == "SWING_HIGH" and current_price < event_price * 0.98:
    return {"direction": "BUY", "confidence": 0.80, "comment": "Oversold after swing"}
```

### **Strategy 3: Confirmation Wait**
```python
time_since = trigger_reason.get("time_since_first_event", 0)
if time_since > 10:  # انتظر 10 دقائق للتأكيد
    return {"direction": "BUY", "confidence": 0.90}
else:
    return {"direction": "WAIT", "confidence": 0.3, "comment": "Waiting for confirmation"}
```

---

## ⚠️ Common Pitfalls:

1. ❌ **نسيان `trigger_reason=None` check:**
   ```python
   # خطأ:
   event_type = trigger_reason["primary_event_type"]  # Crash!
   
   # صح:
   if trigger_reason:
       event_type = trigger_reason.get("primary_event_type")
   ```

2. ❌ **Over-reliance على Events:**
   - Event System ليس معصوماً
   - دائماً ادمج مع TA (RSI, EMA, etc.)

3. ❌ **Ignoring Cooldown:**
   - النظام لن يسمح بجلسات < 15m
   - لا تحاول تجاوزه

---

## 📚 للمزيد:

- **الدستور الكامل:** `docs/EVENT_DRIVEN_CONSTITUTION.md`
- **كود المثال:** `scripts/demo_event_driven_court.py`
- **Event Detector:** `src/intelligence/swing_event_detector.py`

---

**تمنياتنا بالنجاح! 🚀**

</div>
