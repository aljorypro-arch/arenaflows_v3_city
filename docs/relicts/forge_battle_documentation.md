<div dir="rtl">

# 🏛️ بروتوكول معركة الصهر (Forge Battle Protocol)

**الإصدار:** 2.0 (Triad Architecture)
**التاريخ:** 2026-01-25
**الحالة:** نشط (Active)

---

## 1. نظرة عامة (Overview)
هذا النظام هو بيئة محاكاة عالية الدقة (`Simulation Environment`) تهدف إلى اختبار استراتيجيات التداول السيادية (`Sovereign Strategies`) "خارج الصندوق" باستخدام بيانات حقيقية (Backtesting with Live Mechanics).

### الملفات الأساسية
*   **المحرك الرئيسي:** `src/lab/forge/battle/triad_1_asset.py`
    *   يقوم بجلب بيانات Binance التاريخية (Time Machine).
    *   يشغل الاستراتيجيات في بيئة معزولة.
    *   يحتوي على **MockMarket** (سوق وهمي) لربط الاستراتيجية بالمحفظة الوهمية.
*   **أداة الرسم:** `src/lab/forge/battle/render_dump_chart.py`
    *   توليد ملف HTML تفاعلي يعرض الشموع والمؤشرات (MACD/Vol).
*   **المخرجات:**
    *   `battle_data_dump.json`: البيانات الخام.
    *   `battle_trades_dump.json`: سجل الصفقات.
    *   `battle_dump_chart.html`: التشارت المرئي.

---

## 2. آلية العمل (Workflow)
1.  **الجلب (Fetch):** يتم سحب بيانات (مثلاً 10 أيام) بأثر رجعي.
2.  **الحقن (Injection):** يتم تزويد الاستراتيجية بـ `MockMarket` لكي تتمكن من قراءة `get_position()` دون الاتصال بالمنصة الحقيقية.
3.  **المعركة (The Battle):** تمرير البيانات شمعة بشمعة.
4.  **القرار (Verdict):** يقرر القاضي (الاستراتيجية) البيع أو الشراء.
5.  **التسجيل (Execution):** يتم خصم العمولة وتسجيل الربح/الخسارة في `Portfolio`.

---

## 3. كيفية التشغيل
من التيرمينال (Root Directory):
```bash
python src/lab/forge/battle/triad_1_asset.py
```

بعد الانتهاء، افتح الملف الناتج `src/lab/forge/battle/battle_dump_chart.html` في المتصفح لرؤية النتائج.

</div>
