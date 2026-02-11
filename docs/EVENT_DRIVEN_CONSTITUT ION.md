<div dir="rtl">

# 📜 دستور المحكمة المُحركة بالأحداث (Event-Driven Court Constitution)

**الإصدار:** 3.0 Event Edition  
**تاريخ الإصدار:** 2026-02-11  
**السيادة:** ArenaFlows V2 City  
**النظام:** Event-Driven Court System

---

## 🎯 المقدمة: التحول الجذري

بموجب **القرار السيادي الأعلى**، تم إلغاء نظام الجدولة (Scheduler-Based Court) واستبداله بـ **نظام المحكمة المُحركة بالأحداث** (Event-Driven Court System).

### **الفرق الجذري:**

| المعيار | النظام القديم (V3 Scheduler) | النظام الجديد (V3 Event-Driven) |
|--------|------------------------------|----------------------------------|
| **التردد** | كل 1-5 دقائق (1440 جلسة/يوم) | عند تشكّل Swings فقط (5-15 جلسة/يوm) |
| **المحفز** | الوقت (Time-Based) | الأحداث (Event-Based) |
| **الكفاءة** | 95%+ جلسات WAIT | 80%+ جلسات حقيقية |
| **البيانات** | Prices فقط | Prices + **Event Metadata** |
| **التسجيل** | sessions.timestamp | sessions.trigger_type + trigger_data |

---

## 📐 البنية الجديدة (New Architecture)

### **المكونات الأساسية:**

```
Event-Driven Court System
├── SwingEventDetector      ← يكشف swings من OHLCV
├── CourtTriggerQueue       ← يجمع الأحداث + cooldown logic
├── SovereignCandleMonitor  ← يراقب إغلاق الشموع
└── CouncilSession          ← يستقبل trigger_reason جديد
```

### **Data Flow الجديد:**

```
Market Data (BTCUSDT 15m)
    ↓
DataWarehouse (Buffer)
    ↓
SwingEventDetector.detect_events()  ← يكشف swing high/low
    ↓
CourtTriggerQueue.add_event()       ← يضيف للQueue
    ↓
CandleMonitor.check_candle_close()  ← كل candle 15m
    ↓
on_candle_close() callback
    ↓
trigger_queue.should_convene_court()  ← يفحص: events + cooldown
    ↓
council.convene(..., trigger_reason=metadata)  ← الجلسة!
```

---

## 🏛️ المادة الأولى: بروتوكول القضاة في النظام الجديد

### **1.1 التوافق مع Event System:**

**القضاة يقسمون إلى فئتين:**

#### **أ) القضاة الكلاسيكيون (Event-Oblivious):**
- لا يعرفون شيئاً عن Events
- يستقبلون فقط `prices` و `position`
- **متوافقون 100%** مع النظام الجديد
- مثال: `Judge_Sovereign_Fusion`, `Judge_Trend`

```python
async def get_verdict(self, prices: dict, position: dict = None):
    """القاضي العادي - لا يعلم عن الأحداث"""
    price = prices.get("BTCUSDT", 0)
    # منطق القاضي الكلاسيكي
    return {"direction": "BUY", "confidence": 0.8, ...}
```

#### **ب) القضاة المُدركون للأحداث (Event-Aware):**
- يستقبلون `trigger_reason` إضافي
- يتخذون قرارات أذكى بناءً على **سبب الانعقاد**
- **الجيل الجديد** من القضاة

```python
async def get_verdict(self, prices: dict, position: dict = None, trigger_reason: dict = None):
    """القاضي المُدرك للأحداث"""
    price = prices.get("BTCUSDT", 0)
    
    # استخدام Event Metadata
    if trigger_reason:
        event_type = trigger_reason.get("primary_event_type")  # "SWING_HIGH" / "SWING_LOW"
        event_price = trigger_reason.get("triggering_event", {}).get("price")
        time_since = trigger_reason.get("time_since_first_event")
        
        # منطق ذكي بناءً على الحدث
        if event_type == "SWING_LOW" and price > event_price * 1.02:
            return {"direction": "BUY", "confidence": 0.95, "comment": "Swing low breakout"}
    
    # Fallback logic
    return {"direction": "WAIT", ...}
```

### **1.2 هيكل trigger_reason:**

```python
trigger_reason = {
    "primary_event_type": "SWING_HIGH" | "SWING_LOW" | "MIXED",
    "total_events_pending": int,           # عدد الأحداث المعلقة
    "time_since_first_event": float,       # دقائق منذ أول حدث
    "triggering_event": {                  # الحدث الأول
        "type": "SWING_HIGH",
        "symbol": "BTCUSDT",
        "price": 95234.50,
        "timestamp": "2026-02-11T11:30:00"
    },
    "all_events": [...]                    # جميع الأحداث
}
```

---

## 📋 المادة الثانية: دليل بناء قاضي Event-Aware

### **2.1 Template الأساسي:**

```python
from src.core.agent import BaseAgent
from typing import Dict, Any, Optional

class Judge_EventMaster(BaseAgent):
    """
    قاضي مُدرك للأحداث - يتخذ قرارات بناءً على Swing formations
    
    الفلسفة:
    - يشتري عند كسر swing low + momentum
    - يبيع عند كسر swing high + momentum
    - WAIT في باقي الحالات
    """
    
    def __init__(self, name: str, bus: Any, weight: float = 5.0):
        super().__init__(name, bus)
        self.weight = weight
        self.required_timeframes = ["15m"]  # Event System يعمل على 15m
    
    async def setup(self):
        """تجهيز المؤشرات"""
        self.engine.enable_indicator("rsi")
        self.engine.enable_indicator("ema")
    
    async def get_verdict(
        self, 
        prices: Dict[str, float], 
        position: Optional[Dict] = None,
        trigger_reason: Optional[Dict] = None  # ← الإضافة الجديدة
    ) -> Dict[str, Any]:
        """
        الحكم المُدرك للأحداث
        
        Args:
            prices: أسعار السوق الحالية
            position: المركز المفتوح (إن وجد)
            trigger_reason: سبب انعقاد المحكمة (Event metadata)
        """
        symbol = "BTCUSDT"
        current_price = prices.get(symbol, 0)
        
        # 1. إذا لا يوجد trigger_reason، استخدم منطق كلاسيكي
        if not trigger_reason:
            return {"direction": "WAIT", "confidence": 0.1, "comment": "No event trigger"}
        
        # 2. استخراج Event data
        event_type = trigger_reason.get("primary_event_type")
        trigger_event = trigger_reason.get("triggering_event", {})
        event_price = trigger_event.get("price", current_price)
        
        # 3. منطق القرار
        if position and position.get("size", 0) != 0:
            # إدارة مركز مفتوح
            return self._manage_position(position, current_price, event_type)
        
        # 4. دخول جديد
        if event_type == "SWING_LOW":
            # Swing low detected - فرصة شراء محتملة
            if current_price > event_price * 1.015:  # كسر 1.5% فوق swing
                return {
                    "direction": "BUY",
                    "confidence": 0.90,
                    "comment": f"Swing low breakout @ {event_price:.2f}",
                    "stop_loss": event_price * 0.995,
                    "take_profit": event_price * 1.03
                }
        
        elif event_type == "SWING_HIGH":
            # Swing high detected - فرصة بيع محتملة
            if current_price < event_price * 0.985:  # كسر 1.5% تحت swing
                return {
                    "direction": "SELL",
                    "confidence": 0.90,
                    "comment": f"Swing high breakdown @ {event_price:.2f}",
                    "stop_loss": event_price * 1.005,
                    "take_profit": event_price * 0.97
                }
        
        # Default: انتظر
        return {"direction": "WAIT", "confidence": 0.5, "comment": "Monitoring swing"}
    
    def _manage_position(self, position, current_price, event_type):
        """إدارة المراكز المفتوحة"""
        side = position.get("side")
        entry = position.get("entry_price", current_price)
        
        # خروج عند إشارة معاكسة
        if (side == "LONG" and event_type == "SWING_HIGH") or \
           (side == "SHORT" and event_type == "SWING_LOW"):
            return {
                "direction": "EXIT",
                "confidence": 1.0,
                "comment": f"Reverse swing detected"
            }
        
        return {"direction": "HOLD", "confidence": 0.8, "comment": "Trend riding"}
```

### **2.2 Best Practices:**

1. ✅ **Always handle `trigger_reason=None`** - للتوافق مع Flashback القديم
2. ✅ **Use event metadata wisely** - لا تعتمد عليه 100%
3. ✅ **Combine with TA** - Event + RSI/EMA أقوى من Event وحده
4. ✅ **Document your logic** - اشرح لماذا تستخدم Event بهذه الطريقة

---

## 🔧 المادة الثالثة: التكامل مع reign_sovereign_v3_event.py

### **3.1 إضافة قاضي جديد:**

**الطريقة الأولى: Plugin System (strategies/active/)**

```python
# 1. أنشئ الملف
# src/strategies/active/Judge_YourName.py

class Judge_YourName(BaseAgent):
    # ... (كما في Template أعلاه)
```

```python
# 2. reign_sovereign_v3_event.py سيحمله تلقائياً
# لكن يجب إضافته للقائمة:

target_judges_names = [
    "Judge_Sovereign_Fusion",
    "Judge_YourName"  # ← أضف هنا
]
```

**الطريقة الثانية: Core Judges (court2/judges/)**

```python
# 1. أنشئ الملف
# src/court2/judges/your_judge.py

class Judge_YourJudge:
    def __init__(self, weight: float = 5.0):
        self.name = "Judge_YourJudge"
        self.weight = weight
    
    async def get_verdict(self, prices, position=None, trigger_reason=None):
        # ... منطق القاضي
```

```python
# 2. في reign_sovereign_v3_event.py:
from src.court2.judges.your_judge import Judge_YourJudge

# ثم أضفه للمحكمة:
judges.append(Judge_YourJudge(weight=6.0))
```

### **3.2 اختبار القاضي:**

```bash
# 1. Dry run test
python scripts/reign_sovereign_v3_event.py

# 2. راقب logs
tail -f logs/reign_v3_event.log | grep "Judge_YourName"

# 3. تحقق من قاعدة البيانات
python scripts/inspect_flashback_db.py
```

---

## 📊 المادة الرابعة: Event Types ومعانيها

### **4.1 أنواع الأحداث:**

```python
from src.court2.event_types import EventType

EventType.SWING_HIGH    # قمة محلية (resistance)
EventType.SWING_LOW     # قاع محلي (support)
EventType.STRUCTURE_BREAK  # كسر هيكلي (future)
EventType.LIQUIDITY_SWEEP  # مسح سيولة (future)
```

### **4.2 متى تُكتشف:**

- **SWING_HIGH:** عندما `high[i] > high[i-1] and high[i] > high[i+1]`
- **SWING_LOW:** عندما `low[i] < low[i-1] and low[i] < low[i+1]`

### **4.3 Cooldown Period:**

- **Default: 15 دقيقة** بين الجلسات
- يمنع over-trading
- قابل للتعديل في `CourtTriggerQueue(cooldown_minutes=15)`

---

## 🛡️ المادة الخامسة: Backward Compatibility

### **5.1 القضاة القديمة:**

**جميع القضاة القديمة تعمل!**

```python
# قاضي قديم (بدون trigger_reason)
async def get_verdict(self, prices, position=None):
    return {"direction": "WAIT", ...}

# CouncilSession يناديه بدون trigger_reason
# await judge.get_verdict(prices, position)
```

### **5.2 CouncilSession Logic:**

```python
# في src/court2/council.py:

# يفحص signature القاضي:
import inspect
sig = inspect.signature(judge.get_verdict)

if "trigger_reason" in sig.parameters:
    # القاضي Event-Aware
    verdict = await judge.get_verdict(prices, position, trigger_reason=trigger_data)
else:
    # القاضي كلاسيكي
    verdict = await judge.get_verdict(prices, position)
```

---

## 📝 المادة السادسة: التسجيل والتوثيق

### **6.1 قاعدة البيانات:**

**flashback_v5.db - sessions table:**

```sql
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    timestamp TEXT,
    symbol TEXT,
    final_action TEXT,
    final_score REAL,
    trigger_type TEXT,        -- ← جديد: "SWING_HIGH", "SWING_LOW", etc.
    trigger_data TEXT,        -- ← جديد: JSON metadata
    time_since_event REAL     -- ← جديد: minutes
);
```

### **6.2 Logging Best Practices:**

```python
import logging
logger = logging.getLogger(__name__)

# في القاضي:
logger.info(f"Event detected: {event_type} @ {event_price:.2f}")
logger.debug(f"Trigger metadata: {trigger_reason}")
```

---

## 🎯 الخلاصة: القواعد الذهبية

1. ✅ **Event System اختياري** - القضاة القديمة تعمل
2. ✅ **Event-Aware أقوى** - استخدم trigger_reason للقرارات الأذكى
3. ✅ **Always handle None** - تحقق من `trigger_reason is not None`
4. ✅ **Cooldown محترم** - لا تحاول التحايل عليه
5. ✅ **Test في Demo أولاً** - قبل Live
6. ✅ **Document كل شيء** - اشرح منطق Event logic

---

## 📚 مراجع إضافية:

- `docs/ARCHITECTURE.md` - بنية النظام العامة
- `docs/JUDGE_CONSTITUTION.md` - دستور القضاة الكلاسيكي
- `src/intelligence/swing_event_detector.py` - كود كشف الأحداث
- `src/court2/trigger_queue.py` - منطق Queue + Cooldown
- `scripts/demo_event_driven_court.py` - مثال تجريبي

---

**ختام سيادي:**

هذا الدستور هو **المرجع الوحيد** لبناء قضاة Event-Driven. أي قاضٍ يستخدم `trigger_reason` يجب أن يلتزم بهذا البروتوكول.

**التاريخ:** 2026-02-11  
**التوقيع:** Sovereign Court System V3.0

</div>
