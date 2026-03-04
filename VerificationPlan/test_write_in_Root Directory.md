<div dir="rtl">

# هدف التنفيذ (Goal Description)
فرض قانون سيادي صارم (RULE-110 / LAYER 12) يمنع وكلاء النظام (Agents) من الكتابة في المجلد الجذري `Root Directory`، ويشترط فحص نقاء الجذر (وجود 5 ملفات فقط) قبل السماح بإنشاء لقطة سيادية (Sovereign Snapshot) عبر `sovereign_snapshot.py`.

## التغييرات المقترحة (Proposed Changes)

### 1. الدستور وقوانين السيادة (Constitution)
#### [MODIFY] [SKILL.md](file:///D:/SovereignCanvas/arenaflows_v2_city/.agent/skills/GEMINI/SKILL.md)
*   إضافة طبقة جديدة: `LAYER 12 — ROOT ZONE PROTECTION`
*   إضافة `RULE-110 — Root Read-Only`: يمنع النظام من إنشاء، تعديل، أو وضع أي ملفات في المسار الجذري باستثناء قائمة السماح الصارمة (Whitelist).

### 2. آلية اللقطات السيادية (Snapshot Workflow)
#### [MODIFY] [snapshot.md](file:///D:/SovereignCanvas/arenaflows_v2_city/.agent/workflows/snapshot.md)
*   تعديل خطوات سير العمل لتشمل شرطاً يلزم الوكيل بتشغيل أداة التحقق من الجذر (أو قراءة التقرير `files_root.md`) قبل بدء تشغيل السكربت.

### 3. السكربت التنفيذي (Execution Logic)
#### [MODIFY] [sovereign_snapshot.py](file:///D:/SovereignCanvas/arenaflows_v2_city/scripts/sovereign_snapshot.py)
*   حقن كود في بداية السكربت يقوم بمسح المسار الجذري.
*   مقارنة الملفات الموجودة حالياً بقائمة السماح (Whitelist):
    *   `.gitignore`
    *   `requirements.txt`
    *   `requirements_conda.txt`
    *   `SOVEREIGN_V2_MANIFESTO.md`
    *   `replay_fast_core.cp313-win_amd64.pyd`
*   إذا وجد أي ملف إضافي (مثلا `README.md` العائد بالخطأ، أو `output.log` الجديد):
    *   يتم **إيقاف** عملية الـ Snapshot فوراً.
    *   إخراج رسالة خطأ سيادية "⚠️ Root Contaminated! Clean the root directory before taking a snapshot."

## خطة التحقق (Verification Plan)
### اختبار الفشل (Failure Test):
1.  سأقوم بإنشاء ملف مؤقت `test_violation.txt` في الجذر.
2.  سأحاول تشغيل `python scripts/sovereign_snapshot.py "Test"`
3.  يجب أن يفشل السكربت ويرفض أخذ اللقطة.

### اختبار النجاح (Success Test):
1.  سأحذف `test_violation.txt` ليعود الجذر نقياً.
2.  أُشغل `sovereign_snapshot.py` مرة أخرى.
3.  يجب أن يكتمل الكود ويقوم بعمل اللقطة السيادية (`git add` + `git commit`).

</div>
