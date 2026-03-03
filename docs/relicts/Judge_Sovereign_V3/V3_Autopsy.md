<div dir="rtl">

# 💎 تشريح الجوهرة السيادية (V3 Monolith Autopsy)

> [!IMPORTANT]
> **تحذير سيادي:** هذا الملف `Judge_Sovereign_V3.py` هو "قدس الأقداس" في النظام الحالي.
> أي تعديل فيه يجب أن يتم بحذر شديد، والأفضل اتباع مبدأ **"الوراثة بدلاً من التعديل" (Inheritance over Modification)**.

---

## 🏗️ الهيكلة العامة (Architecture)
الملف مصمم ليكون **مستقلاً ذاتياً (Self-Contained)**، يتكون من ثلاث طبقات داخلية (Nested/Local Classes) لضمان عدم تأثره بأي تغييرات خارجية.

### 🏛️ الطبقة الأولى: القارئ (The Reader) - `SwingWaves_V3`
*   **المصدر:** مشتق من `SwingMACD_v10` (الجوكر).
*   **الوظيفة:** تحويل البيانات الخام (OHLCV) إلى "موجات" (ZigZag) وقياس طاقتها.
*   **المنطق الأساسي:**
    *   `analyze_structure()`: تقارن الموجة الحالية بالموجة السابقة.
    *   إذا كان الزخم أعلى ← `IMPULSE_EXTENSION`.
    *   إذا كان الزخم أقل من 50% ← `POTENTIAL_CORRECTION` (إشارة خروج مبكرة).

### 🎯 الطبقة الثانية: القناص (The Sniper) - `SwingSovereignCorrection_V3`
*   **المصدر:** يرث من الطبقة الأولى `SwingWaves_V3`.
*   **الوظيفة:** البحث عن "الفخ" (A-B-C Trap) بدقة المليمتر.
*   **الأسلحة:**
    1.  **قياس B:** هل هي `REGULAR` (90-105%) أم `EXPANDED` (>105%) أم `RUNNING`؟
    2.  **كشف الوجوه (Micro-Structures):** يبحث عن `MICRO_W` (للشراء) أو `MICRO_M` (للبيع) في موجات الهيستوجرام.
    3.  **خدعة الانعكاس الصفري (Zero Reverse):**
        *   إذا ظهر نموذج `Micro` **وكان الزخم الحالي قوياً جداً (>150% من السابق)**.
        *   يتم تفعيل `SOVEREIGN_OVERRIDE` وتجاهل انتظار كسر القاع (C).

### ⚔️ الطبقة الثالثة: الحاكم (The Judge) - `Judge_Sovereign_V3`
*   **المصدر:** يرث من `BaseAgent`.
*   **الوظيفة:** المدير التنفيذي الذي يربط كل شيء.
*   **آلية اتخاذ القرار (`get_verdict`):**
    1.  **طور الصيد (Hunting):**
        *   يستدعي "القناص".
        *   إذا أعطى القناص إشارة `PREPARE_IMPULSE` + تأكيد الاتجاه (`Trend`) ← قرار `LONG` أو `SHORT`.
    2.  **طور الركوب (Riding):**
        *   يستدعي "القارئ".
        *   إذا تحول الهيكل إلى `POTENTIAL_CORRECTION` ← قرار `EXIT`.

---

## ⚡ كيف تعدل بأمان؟ (Safe Modification Protocol)

لا تلمس الملف الأصلي! استخدم هذا القالب في ملف جديد:

```python
from src.strategies.Judge_Sovereign_V3 import Judge_Sovereign_V3

class Judge_Custom(Judge_Sovereign_V3):
    
    async def get_verdict(self, symbol):
        # 1. خذ رأي الملك
        verdict = await super().get_verdict(symbol)
        
        # 2. عدل عليه (فيتو)
        if verdict['direction'] == 'LONG':
             if some_custom_condition:
                 verdict['direction'] = 'WAIT'
                 
        return verdict
```

---

## 📊 مفاتيح البيانات (Data Keys)
هذه المصفوفة التي يرجعها القاضي، لا تغير أسماء المفاتيح أبداً:

| المفتاح | الوظيفة | مثال |
| :--- | :--- | :--- |
| `direction` | القرار النهائي | `LONG`, `SHORT`, `EXIT`, `WAIT` |
| `confidence` | درجة الثقة | 0.0 - 1.0 |
| `comment` | التعليل (الخثرته) | `⚡ SNIPER ZERO SECURE...` |
| `debug_waves` | بيانات الرسم على الشارت | `flat_type`, `structure` |

</div>
