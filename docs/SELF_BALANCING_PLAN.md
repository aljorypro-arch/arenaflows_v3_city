<div dir="rtl">

# خطة نظام الاتزان الذاتي للأوزان (Self-Balancing Weight System)

## 🎯 المشكلة المكتشفة

النظام الحالي يعاني من **حلقة مفرغة**:
1. **TrustEngine** يحتاج صفقات منفذة ليتعلم
2. **Meta Judge** يمنع التنفيذ بسبب ضعف الميزان
3. **Governor** لا يُعدّل الأوزان إلا عند أحداث السوق الخارجية
4. **النتيجة**: الأوزان ثابتة → لا تنفيذ → لا تعلم → لا تعديل

## 💡 الحل المقترح

إنشاء **مراقب الشذوذ القضائي (Judicial Anomaly Detector)** الذي:
- يرصد الأنماط الثابتة في التصويت (مثل Chronos الذي يصوت BUY دائماً)
- يحسب "درجة التنوع" لكل قاضٍ
- يُعدّل الأوزان تلقائياً بناءً على **جودة التفكير** وليس **نتائج الصفقات**

---

## 📋 المكونات المطلوبة

### 1. **[جديد] AnomalyDetector** (مراقب الشذوذ)
```python
# src/intelligence/anomaly_detector.py
class AnomalyDetector(BaseAgent):
    """
    يراقب أنماط التصويت ويرصد:
    - القضاة الذين يصوتون بنفس الطريقة دائماً (Chronos, WaveJudge)
    - القضاة ذوي الثقة الثابتة (0.5 دائماً)
    - القضاة المتنوعين والديناميكيين
    """
    
    async def analyze_voting_patterns(self):
        # تحليل آخر 100 قضية
        # حساب "درجة التنوع" = عدد الأفعال المختلفة / إجمالي الأصوات
        # إذا كانت < 0.1 = شذوذ (روبوت)
        pass
    
    async def suggest_weight_adjustment(self):
        # اقتراح أوزان جديدة بناءً على التنوع
        # القضاة المتنوعون → وزن أعلى
        # القضاة الروبوتات → وزن أقل
        pass
```

### 2. **[تعديل] SovereignGovernor**
إضافة وضع جديد: `ANOMALY_CORRECTION`
```python
async def on_anomaly_detected(self, event: ArenaEvent):
    """استقبال تقرير الشذوذ من AnomalyDetector"""
    suggested_weights = event.payload.get("suggested_weights")
    
    # تطبيق الأوزان المقترحة تدريجياً
    self.current_weights = self._blend_weights(
        self.current_weights, 
        suggested_weights, 
        alpha=0.3  # تغيير تدريجي 30%
    )
```

### 3. **[تعديل] FaultTolerantMizan**
إضافة مقياس "جودة الإجماع":
```python
def calculate_consensus_quality(self, testimonies):
    """
    يقيس جودة الإجماع:
    - إذا كل القضاة يقولون نفس الشيء = مشبوه (ربما روبوتات)
    - إذا هناك تنوع معقول = صحي
    """
    unique_actions = len(set(t.action for t in testimonies))
    return unique_actions / len(testimonies)
```

---

## 🔧 خطة التنفيذ

### المرحلة 1: إنشاء مراقب الشذوذ
- [ ] إنشاء `src/intelligence/anomaly_detector.py`
- [ ] تنفيذ منطق تحليل الأنماط
- [ ] الاشتراك في `court.mandate` لجمع البيانات

### المرحلة 2: تعديل الحاكم
- [ ] إضافة `on_anomaly_detected` في `governor.py`
- [ ] تنفيذ `_blend_weights` للتعديل التدريجي
- [ ] إضافة سجل تاريخي للأوزان

### المرحلة 3: تحسين الميزان
- [ ] إضافة `calculate_consensus_quality` في `mizan.py`
- [ ] استخدام جودة الإجماع في حساب النتيجة النهائية

### المرحلة 4: التكامل
- [ ] إضافة `AnomalyDetector` في `live_mission.py`
- [ ] ربطه بـ `Governor` عبر Message Bus
- [ ] اختبار التعديل التلقائي للأوزان

---

## ⚖️ المعايير المقترحة

### درجة التنوع (Diversity Score)
```python
diversity_score = unique_actions / total_votes

if diversity_score < 0.1:
    # روبوت (يصوت نفس الشيء دائماً)
    suggested_weight = 0.05
elif diversity_score > 0.5:
    # ديناميكي وصحي
    suggested_weight = 0.35
else:
    # متوسط
    suggested_weight = 0.20
```

### درجة الثقة الديناميكية
```python
confidence_variance = std_dev(confidence_history)

if confidence_variance < 0.01:
    # ثقة ثابتة (0.5 دائماً) = مشبوه
    penalty = -0.1
else:
    # ثقة متغيرة = تفكير حقيقي
    bonus = +0.05
```

---

## 🔄 آلية التنسيق (Coordination Mechanism)

### المشكلة: الازدواجية المحتملة
إذا كان لدينا **3 مصادر** لتعديل الأوزان:
1. **AnomalyDetector** → يعدل بناءً على الأنماط
2. **TrustEngine** → يعدل بناءً على نتائج الصفقات
3. **Governor** → يعدل بناءً على أحداث السوق

**السؤال:** كيف نمنع التضارب والازدواجية؟

### الحل: نظام الأولويات والدمج الذكي

```python
class WeightCoordinator(BaseAgent):
    """
    منسق الأوزان المركزي.
    يستقبل إشارات التعديل من جميع المصادر ويدمجها بذكاء.
    """
    
    def __init__(self):
        self.signals = {
            "anomaly": None,      # من AnomalyDetector
            "trust": None,        # من TrustEngine
            "governor": None      # من Governor
        }
        self.priorities = {
            "governor": 1.0,      # أعلى أولوية (أحداث حرجة)
            "trust": 0.7,         # أولوية متوسطة (نتائج حقيقية)
            "anomaly": 0.5        # أولوية منخفضة (تصحيح تدريجي)
        }
    
    async def on_weight_signal(self, event: ArenaEvent):
        """استقبال إشارة تعديل من أي مصدر"""
        source = event.payload.get("source")  # anomaly/trust/governor
        suggested_weights = event.payload.get("weights")
        
        # تخزين الإشارة
        self.signals[source] = {
            "weights": suggested_weights,
            "timestamp": datetime.now(),
            "confidence": event.payload.get("confidence", 0.5)
        }
        
        # دمج الإشارات
        final_weights = self._blend_signals()
        
        # إرسال الأوزان النهائية للحاكم
        await self.emit("weights.coordinated", {
            "weights": final_weights,
            "sources_used": [s for s in self.signals if self.signals[s]]
        })
    
    def _blend_signals(self) -> Dict[str, float]:
        """
        دمج ذكي للإشارات بناءً على:
        1. الأولوية (Priority)
        2. حداثة الإشارة (Freshness)
        3. ثقة المصدر (Confidence)
        """
        base_weights = {"WaveJudge": 0.4, "Oracle": 0.3, "Chronos": 0.3}
        
        for source in ["governor", "trust", "anomaly"]:
            signal = self.signals.get(source)
            if not signal:
                continue
            
            # حساب "قوة التأثير"
            age_seconds = (datetime.now() - signal["timestamp"]).total_seconds()
            freshness = max(0, 1 - (age_seconds / 3600))  # تتلاشى بعد ساعة
            
            influence = (
                self.priorities[source] * 
                freshness * 
                signal["confidence"]
            )
            
            # دمج تدريجي
            for judge, weight in signal["weights"].items():
                if judge in base_weights:
                    base_weights[judge] = (
                        base_weights[judge] * (1 - influence) + 
                        weight * influence
                    )
        
        # تطبيع الأوزان (المجموع = 1.0)
        total = sum(base_weights.values())
        return {k: v/total for k, v in base_weights.items()}
```

### 📊 مثال عملي

**السيناريو:**
- **AnomalyDetector** يقول: "Chronos روبوت، خفض وزنه إلى 0.1"
- **TrustEngine** يقول: "SovereignLight دقيق جداً، ارفع وزنه إلى 0.35"
- **Governor** يقول: "صدمة سيولة! WhaleHunter يصبح 0.55"

**النتيجة المدمجة:**
```python
final_weights = {
    "WhaleHunter": 0.55,  # من Governor (أولوية 1.0)
    "SovereignLight": 0.25,  # من Trust (أولوية 0.7) مخفف
    "Oracle": 0.15,
    "Chronos": 0.05  # من Anomaly (أولوية 0.5) مخفف
}
```

### ⚖️ قواعد التنسيق

1. **Governor له الأولوية القصوى**
   - في حالات الطوارئ (صدمة سيولة، أخبار حرجة)
   - يُلغي مؤقتاً تأثير المصادر الأخرى

2. **TrustEngine يعمل في الخلفية**
   - يُعدّل الأوزان تدريجياً (influence = 0.7)
   - يحتاج 10+ صفقات ليكون له تأثير ملموس

3. **AnomalyDetector يصحح ببطء**
   - يُعدّل بنسبة 5-10% فقط في كل دورة
   - يعمل كـ "مثبت استقرار" طويل المدى

4. **الإشارات القديمة تتلاشى**
   - بعد ساعة، تأثير الإشارة = 0
   - يمنع تراكم التعديلات القديمة

---

## 🎯 الخلاصة

**لا ازدواجية!** بل **تكامل ذكي:**
- كل مصدر له دور محدد
- الأولويات واضحة
- الدمج تدريجي ومتناغم
- النتيجة النهائية = **أوزان متوازنة** تعكس كل المدخلات

---

> [!IMPORTANT]
> **الميزة الأساسية:** النظام **يعمل في كل الحالات**:
> - **بدون صفقات** → AnomalyDetector يصحح الأنماط
> - **مع صفقات** → TrustEngine يضيف التعلم الحقيقي
> - **في الطوارئ** → Governor يتدخل فوراً

</div>
