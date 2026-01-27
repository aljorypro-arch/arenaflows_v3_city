<div dir="rtl">

# 📜 تشريح القاضي السيادي (Judge Sovereign Autopsy)
**المسار:** `src/strategies/Judge_SovereignCycle.py`
**الرتبة:** القائد الأعلى (The Supreme Commander)
**الهدف:** إدارة دورة حياة الصفقة من الصيد (Hunting) إلى الركوب (Riding) ثم الخروج (Exit).

---

## 🏗️ الهيكل المعماري (Architecture)
يعمل القاضي كـ "عقل مدبر" (Orchestrator) لا يقوم بالحسابات بنفسه، بل يستعين بخبراء (Experts):

1.  **القناص (`SwingSovereignCorrection`):** مسؤول عن مرحلة الدخول (Phase 1).
2.  **قارئ الموجات (`SwingWaves`):** مسؤول عن مرحلة الإدارة (Phase 2).

### 🔄 دورة الحياة (The Cycle)

```mermaid
graph TD
    A[Start] --> B{Is In Trade?}
    B -- No --> C[Phase 1: Hunting]
    B -- Yes --> D[Phase 2: Riding]
    
    subgraph "Phase 1: Hunting (Entry)"
    C --> C1[Call SwingSovereignCorrection]
    C1 --> C2{Signal == PREPARE_IMPULSE?}
    C2 -- Yes --> C3[Check Trend & Overrides]
    C3 --> C4[EXECUTE ENTRY]
    C2 -- No --> C5[WAIT]
    end
    
    subgraph "Phase 2: Riding (Management)"
    D --> D1[Call SwingWaves]
    D1 --> D2{Structure Analysis}
    D2 -- IMPULSE_EXTENSION --> D3[HOLD (Riding)]
    D2 -- POTENTIAL_CORRECTION --> D4[EXIT NOW]
    end
```

---

## 🧠 المنطق التفصيلي (Logic Breakdown)

### 1. مرحلة الصيد (Hunting Phase)
**المسؤول:** `SwingSovereignCorrection.py`
**الهدف:** اكتشاف نهاية التصحيح (Flat patterns).

*   **المدخلات (Inputs):** يرسل القاضي `df` إلى القناص.
*   **المخرجات المنتظرة (Expected Outputs):**
    *   `flat_type`: نوع التصحيح (Regular, Running, Expanded).
    *   `signal`: إشارة الدخول (`PREPARE_IMPULSE` هي كلمة السر).
    *   `b_retracement_pct`: عمق الموجة B.
    *   `sub_waves`: عدد الموجات الفرعية.

*   **قواعد اتخاذ القرار (Decision Rules):**
    *   **IF** `signal == "PREPARE_IMPULSE"`:
        *   **THEN** Check `ZERO_REVERSE` (Override).
        *   **IF** Bullish -> `LONG`.
        *   **IF** Bearish -> `SHORT`.
    *   **ELSE**:
        *   `WAIT` (مع تعليل السبب: انتظار الموجة C، أو الارتداد غير كافٍ).

### 2. مرحلة الركوب (Riding Phase)
**المسؤول:** `SwingWaves.py`
**الهدف:** البقاء في الصفقة ما دامت الموجة قوية.

*   **المدخلات:** `df` و `analyze_structure`.
*   **المخرجات:**
    *   `structure`: حالة السوق (`IMPULSE_EXTENSION` أو `POTENTIAL_CORRECTION`).
    *   `next_move_hint`: تلميح الخطوة القادمة.

*   **قواعد الخروج (Exit Rules):**
    *   **IF** `structure == "POTENTIAL_CORRECTION"` OR `hint == "PREPARE_FOR_ENTRY"`:
        *   **ACTION:** `EXIT` (الخروج الفوري).
        *   **التعليل:** الموجة تظهر ضعفاً وبداية تصحيح جديد.
    *   **ELSE**:
        *   `WAIT` (الاحتفاظ بالصفقة - Let profits run).

---

## 🛡️ الثوابت والقيود (Constants & Constraints)
*   **Timeframe:** `5m` (سرعة الحرب).
*   **Confidence Score:**
    *   `0.95`: دخول قياسي (Sniper).
    *   `0.99`: دخول سيادي (Zero Reverse Override).
    *   `1.0`: خروج اضطراري (Exit Signal).

## ⚠️ مناطق الخطر (Forbidden Zones)
لا تقم بتعديل هذه المناطق دون حذر شديد:
1.  **منطق الخروج:** الاعتماد على `structure` من `SwingWaves`. أي تغيير في مسميات `SwingWaves` سيكسر القاضي فوراً.
2.  **كلمة السر:** `PREPARE_IMPULSE` هي المفتاح الوحيد للدخول. تغييرها في `SwingSovereignCorrection` يتطلب تغييرها هنا.

</div>
