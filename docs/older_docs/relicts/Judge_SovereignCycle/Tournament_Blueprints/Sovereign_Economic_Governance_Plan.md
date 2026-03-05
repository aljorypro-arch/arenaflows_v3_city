# بروتوكول السيادة الاقتصادية للوكلاء (Sovereign Economic Governance - SEG)

يهدف هذا التطوير إلى تحويل قضاة **ArenaFlows** من مجرد محللين فنيين إلى "وكلاء مسؤولين اقتصادياً" (Economically Accountable Agents)، مستلهمين من فلسفة مشروع **ClawWork**.

## Proposed Changes

### [Core: Justice System]
تطوير نظام "الكارما" الحالي إلى محرك ميزانية متكامل.

#### [MODIFY] [council.py](file:///d:/SovereignCanvas/arenaflows_v2_city/src/court2/council.py)
- ربط عملية التصويت بتكلفة افتراضية (Gas Fee).
- استدعاء محرك الأرباح لتحديث ميزانية كل قاضٍ بعد كل صفقة مغلقة.

#### [NEW] [sovereign_credits.py](file:///d:/SovereignCanvas/arenaflows_v2_city/src/court2/sovereign_credits.py)
خزنة البيانات المالية للقضاة:
- `Initial_Balance`: 1000 SC.
- `Vote_Cost`: تكلفة ثابتة لكل تصويت.
- `Profit_Share`: نسبة من أرباح الصفقة تضاف لميزانية القاضي المشارك.
- `Liquidation_Limit`: إذا وصلت الميزانية للصفر، يتم تعليق القاضي.

#### [MODIFY] [mizan.py](file:///d:/SovereignCanvas/arenaflows_v2_city/src/court2/mizan.py)
- تحديث معادلة الوزن لإدراج "العائد على الاستثمار الافتراضي" (Virtual ROI) كعامل أساسي.

---
*تمت الأرشفة كخطة مستقبلية بتاريخ 2026-02-18.*
