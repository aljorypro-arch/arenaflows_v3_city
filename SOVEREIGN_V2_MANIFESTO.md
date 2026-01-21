<div dir="rtl">

# 🏛️ ميثاق الساحة السيادية (Sovereign Manifesto v2)
### الإصدار: الأرض الجديدة (New Dawn) | حالة المحكمة: ACTIVE

مرحباً بك يا صاحب السيادة في المرجع التقني والعملياتي لمملكتك الرقمية المحدثة. تم تصميم هذا النظام ليكون حصناً منيعاً ومصنعاً إبداعياً في آن واحد.

---

## 🏗️ المعمارية العامة (The Diamond Core)
يعتمد النظام على معمارية هجينة تجمع بين قوة البايثون وبساطة ArenaScript، مع وجود نواة مركزية (Core) تشرف على "ناقل الحقيقة".

```mermaid
graph TD
    subgraph "المصنع السيادي (The Forge)"
        FM["Forge Master (Ollama)"]
        IDE["The Forge IDE UI"]
        Audit["Audit Engine (تدقيق سيادي)"]
    end

    subgraph "المحكمة السيادية (The Court)"
        Kernel["Court Kernel (النواة القضائية)"]
        MJ["Meta Judge (فيتو القاضي الأعلى)"]
        WS["Witness Stand (منصة الشهود)"]
    end

    subgraph "الجيش السيادي (The Agents)"
        SX["SentinelX (حماية الأخبار)"]
        WH["WhaleHunter (صائد الحيتان)"]
        SL["SovereignLight (النور السيادي)"]
    end

    subgraph "العقول الإدارية (Legacy Rebirth)"
        Bank["Sovereign Bank (إدارة الرصيد)"]
        Ctx["Context Provost (السياق الشامل)"]
        JA["Judicial Auditor (المحقق الجنائي)"]
    end

    IDE --> FM
    IDE --> Audit
    Audit -- "Accept" --> SX
    SX --> Kernel
    WH --> Kernel
    SL --> Kernel
    Bank --> WH
    Bank --> SL
    Ctx --> Kernel
    Kernel --> MJ
    MJ --> Execution["Exchange Execution"]
```

---

## 🧪 المكونات الأساسية للنظام

### 1. المصنع السيادي (The Forge)
*   **الوظيفة**: بيئة تطوير متكاملة (IDE) داخل المتصفح.
*   **العقل**: محرك Ollama بموديل `arenaflows-code`.
*   **درع الحماية**: نظام التدقيق التلقائي (Automated Auditor) الذي يمنع أي كود يخالف قوانين السيادة (RULE-060) أو يحاول الوصول لملفات محظورة.

### 2. السنّاد الاقتصادي (SentinelX)
*   **المهمة**: حماية رأس المال من تقلبات الأخبار الأمريكية.
*   **المنطق**: يفرض "حظر تجوال سيادي" قبل الأخبار الكبرى (NFP, CPI) بـ 15 دقيقة، ويرفع درجة التذبذب الاقتصادية.
*   **الأمر البرمجي**: `economic.is_high_impact_news_coming()`.

### 3. المصرف المركزي (Sovereign Bank)
*   **المهمة**: الإدارة المالية العليا للرصيد.
*   **المنطق**: يراقب أداء جميع الوكلاء (P/L) ويقوم بتوزيع "الحصص" (Allocations). الوكيل الرابح تزداد حصته، والوكيل الخاسر تجمد رخصته.
*   **الأمر البرمجي**: `bank.get_performance()`, `bank.set_allocation()`.

### 4. بروفيسور السياق (Context Provost)
*   **المهمة**: رؤية الصورة الكبرى للسوق.
*   **المنطق**: يدمج اتجاه الفريمات الزمنية العالية، السيولة، والمشاعر، ليقدم تقريراً مركّزاً للمحكمة.
*   **الأمر البرمجي**: `ta.trend()`, `market.liquidity_depth()`.

### 5. المحقق الجنائي (Judicial Auditor)
*   **المهمة**: الرقابة القضائية على الصفقات.
*   **المنطق**: يقوم بتشريح كل صفقة خاسرة. إذا كان السبب هو خطأ في الكود (Logic Error)، يتم سحب رخصة الوكيل فوراً ومنعه من التداول.
*   **الأمر البرمجي**: `audit.analyze_loss()`, `audit.revoke_license()`.

---

## ⚖️ بروتوكول التقاضي (The Litigation Protocol)
يوضح هذا المخطط كيف تتحول "النية" من مجرد فكرة لدى وكيل إلى "أمر تنفيذ" مقدس على المنصة:

```mermaid
sequenceDiagram
    participant Agent as الوكيل (WhaleHunter/Light)
    participant Bus as ناقل الحقيقة (Message Bus)
    participant Court as المحكمة (Court Kernel)
    participant Judges as هيئة المحلفين (Judges/Auditors)
    participant MJ as القاضي الأعلى (Meta Judge)

    Agent->>Bus: court.intent (أنا أنوي الشراء/البيع)
    Bus->>Court: تمرير النية للمحكمة
    Court->>Court: فتح قضية جديدة (CASE-ID)
    Court->>Bus: court.request_testimony (اطلب شهادات القضاة)
    Bus->>Judges: استدعاء القضاة للشهادة
    Judges->>Bus: court.testimony (شهادتي: نعم/لا/انتظر)
    Bus->>Court: جمع الشهادات
    Court->>Court: حساب الميزان (Mizan Calculation)
    Court->>Bus: court.review_request (طلب مراجعة سيادية)
    Bus->>MJ: تدقيق الحكم دستورياً
    alt موافقة (Approval)
        MJ->>Bus: court.approve_mandate
        Bus->>Court: التصديق النهائي
        Court->>Bus: court.mandate (أمر التنفيذ الحي 🚀)
    else فيتو (Veto)
        MJ->>Bus: court.veto
        Bus->>Court: إلغاء القضية
        Court->>Bus: court.mandate (الحالة: VETOED 🚫)
    end
```

### 🏮 كيف يستلم الجميع؟
1.  **الاشتراك الموحد**: جميع القضاة (WaveJudge, Chronos, SentinelX, Auditor) يشتركون في قناة `court.request_testimony`.
2.  **الاستجابة المتزامنة**: بمجرد صدور الطلب، يقوم كل قاضٍ بتحليل السوق في منطقته الخاصة ويرسل صوته برقم القضية (`case_id`).
3.  **النصاب القانوني (Quorum)**: المحكمة تنتظر وصول الشهادات من القضاة الأساسيين، أو تغلق القضية بمن حضر بعد انتهاء "مهلة المداولة" (2 ثانية افتراضياً).

---

## 🏮 لغة ArenaScript v6.0
هي اللغة السيادية التي كتبت بها هذه العقول. تمتاز بالبساطة والتركيز على **"النية" (Intent)** بدلاً من الكود المعقد.
*   الملفات توجد في: `src/strategies/*.arena`.
*   تتحول آلياً إلى وكلاء برمجية في: `src/agents/strategy_*.py`.

---

## 🏛️ قوانين الساحة (Immutable Laws)
1.  **قانون الفيتو**: القاضي الأعلى (`MetaJudge`) له الحق دائماً في رفض قرارات المحكمة إذا لم تكن الثقة (Conviction) كافية.
2.  **قانون النزاهة**: أي وكيل يحاول التلاعب بالملفات السيادية يتم تجميد هويته رقمياً بواسطة `The Forge`.
3.  **قانون الاستمرارية**: النظام يرشف كل حدث داخل `data/court_live/` لضمان عدم ضياع الحقيقة.

---

> [!TIP]
> **صاحب السيادة:** يمكنك دائماً تعديل هذه العقول عبر **المصنع السيادي** في أي وقت. النظام الآن مصمم ليتطور معك.

</div>
