# خطة تنفيذ محكمة الوقائع (Facts Court Architecture)

## الهدف
بناء "محكمة وقائع" (Facts Court) تستخرج حقائق السوق الموضوعية دون تحيز بشري أو تدخل من الذكاء الاصطناعي. النظام يفصل تمامًا بين **الاستخراج** (Facts) و **الحكم** (Verdict). الحقائق المستخرجة ستشكل "ملف القضية" (Case File) الذي سيُعرض على قاضي المنطق (LLM) لاحقًا.

## الموقع
سيتم إنشاء جميع الملفات الجديدة في المسار:
`D:\SovereignCanvas\arenaflows_v2_city\src\strategies`

## الهيكل المقترح

سنقوم بإنشاء المكونات المعيارية التالية:

### 0. البروتوكولات الأساسية (`fact_protocol.py`)
- تعريف `Fact` كـ dataclass (غير قابل للتعديل، وموحد).
- تعريف `BaseJudge` كـ abstract base class (يرث من `src.core.agent.BaseAgent`).
- **القواعد**:
    - المدخلات: `pd.DataFrame` (وحقائق السياق السابقة).
    - المخرجات: `Fact` واحدة أو `None`.
    - ممنوع وجود منطق تداول أو آثار جانبية (pure extraction).

### 1. قضاة الوقائع (The Fact Judges)

#### أ. JudgeSwing (`judge_swing.py`)
- **الدور**: الشاهد الأساسي (Foundational Witness).
- **مصدر الحقيقة**: `src.lab.SwingMACD_v10` (ممنوع تجاوز هذا المصدر).
- **المنطق**: 
    - يغلف `SwingMACD_v10`.
    - يستخرج أحداث `High Swing` و `Low Swing`.
    - يمنع التكرار (يبلغ فقط عن القمم/القيعان الجديدة).
- **الحقائق**: `type="SWING"`, `payload={swing_type, price, index}`.

#### ب. JudgeSequence (`judge_sequence.py`)
- **الدور**: المنظّم الهيكلي (The Structurer).
- **المنطق**:
    - ينظر بدقة وحصرًا إلى تدفق حقائق `SWING`.
    - يحدد البنية: `HH` (قمة أعلى)، `HL` (قاع أعلى)، `LH` (قمة أدنى)، `LL` (قاع أدنى).
- **الحقائق**: `type="SEQUENCE"`, `payload={label: "HH", previous: ...}`.

#### ج. JudgeBreak (`judge_break.py`)
- **الدور**: كاشف الاختراق (Breach Detector).
- **المنطق**:
    - يراقب حركة السعر بالنسبة لـ *آخر مستويات Swing مؤكدة* (القادمة من `JudgeSwing`/`JudgeSequence`).
    - يميز بين كسر بالذيل (`WICK`) وكسر بالإغلاق (`CLOSE`).
    - يحسب القوة (`strength`) (مثلاً: عمق اختراق جسم الشمعة).
- **الحقائق**: `type="BREAK"`, `payload={direction, method, strength}`.

#### د. JudgeFailure (`judge_failure.py`)
- **الدور**: كاشف المصائد (Trap Detector).
- **المنطق**:
    - ينشط *فقط بعد* ظهور حقيقة `BREAK`.
    - يراقب الشموع الـ N التالية.
    - يبلغ إذا عاد السعر إلى داخل المستوى المكسور (Fakeout/SFP).
- **الحقائق**: `type="FAILURE"`, `payload={failed: true, bars_after: ...}`.

#### هـ. JudgeImpulse (`judge_impulse.py`)
- **الدور**: مقياس الزخم (Momentum Measurer).
- **المنطق**:
    - يقيس سرعة وحجم الحركة التي *أدت* إلى التكون أو الكسر.
    - يقارن الدفع الحالي بالتصحيح السابق (Is impulse > correction?).
    - يستخدم مدى الشمعة / الزمن.
- **الحقائق**: `type="IMPULSE"`, `payload={ratio: 1.9, momentum: "strong"}`.

### 2. مجمّع السياق (`context_assembler.py`)
- **الدور**: كاتب المحكمة (Court Clerk).
- **المنطق**:
    - يدير الأوركسترا بين القضاة.
    - يمرر مخرجات القضاة السابقين إلى اللاحقين (مثل: Swings -> Sequence).
    - يجمع "ملف القضية" النهائي الصالح (CaseFile).
- **المخرج**: قاموس (Dictionary) قابل للتسلسل (JSON-serializable) جاهز للـ LLM.

## خطوات التنفيذ

1.  **إنشاء `fact_protocol.py`**: تعريف `Fact` و `BaseJudge`.
2.  **إنشاء `judge_swing.py`**: تطبيق غلاف صارم حول `SwingMACD_v10`.
3.  **إنشاء `judge_sequence.py`**: تطبيق منطق نقي لـ HH/HL بدون ضجيج السعر.
4.  **إنشاء `judge_break.py`**: تطبيق مراقبة المستويات.
5.  **إنشاء `judge_failure.py`**: تطبيق التحقق ما بعد الكسر.
6.  **إنشاء `judge_impulse.py`**: تطبيق مقاييس الزخم.
7.  **إنشاء `context_assembler.py`**: ربط كل المكونات معًا.
8.  **التحقق (Verification)**: تشغيل اختبار جاف (dry test) باستخدام بيانات تاريخية للتأكد من توليد الحقائق بشكل صحيح.
    - **ملاحظة**: استخدم الملف `D:\SovereignCanvas\arenaflows_v2_city\src\lab\forge_battle_triad_1asset.py` فقط لمعرفة كيفية جلب البيانات ومكان تخزينها. لا تعدل عليه، استخدمه كمرجع فقط في ملف الاختبار `test_facts_court.py`.

## خطة التحقق (Verification Plan)
- إنشاء وتشغيل سكريبت `test_facts_court.py`.
- تغذيته ببيانات تاريخية (مثلاً: عينة من BTCUSDT).
- التحقق من أن المخرج النهائي (JSON) يحتوي على قصة مترابطة: Swings -> Sequences -> Breaks.
