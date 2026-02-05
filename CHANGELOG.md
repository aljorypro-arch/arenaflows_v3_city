<div dir="rtl">

# 📜 سجل التغييرات السيادي (Sovereign Change Log)

**المشروع:** ArenaFlows v2 (City Edition)  
**التاريخ:** 2026-01-18

---

## 🧹 الإصدار: v8.1.0 - The Global Cleansing (تطهير السباغيتي)
**التاريخ:** 2026-02-05

تم تنفيذ عملية تطهير شاملة (Global Cleansing) لإنقاذ النظام من حالة العشوائية المفرطة. تم تفكيك كافة "القنابل الموقوتة" وإعادة الهيكلة وفق المعايير السيادية الصارمة، وتم تثبيت **ميثاق الهيكلة السيادية** كدستور فني ملزم.

### ⭐ الميزات الجديدة (New Structure & Governance)
1. **Sovereign Structure Protocol:** إطلاق مستند `docs/STRUCTURE_PROTOCOL.md` كقانون أعلى لتنظيم الملفات.
2. **Anti-Time-Bomb Decree:** تحديث `docs/ORGANIZATION_DECREE.md` بمواد قانونية تمنع تكون الملفات العشوائية.
3. **Root Purification:** تنظيف الجذر تماماً ونقل السكربتات إلى `scripts/`.
2. **Library Standardization:** تنظيم المؤشرات والمحركات في `src/libraries/`.
3. **Internal Link Fix:** تصحيح الاستيرادات في **43 ملفاً** وتحديث كافة ملفات الـ `.bat`.
4. **Active Strategies:** نقل الاستراتيجيات النشطة إلى `src/strategies/active/`.

---

## 🚀 الإصدار: v2.5.0 - The Living Entity Update

تحول جذري في النظام من مجرد "أدوات محاكاة" إلى "كيان حي" قادر على الاتصال بالواقع، تنظيم نفسه، وحماية قوانينه.

### ⭐ أبرز الميزات الجديدة (New Features)

#### 1. الوضع الحي (Live Mode Activation)
- **BinanceLiveAgent:** وكيل جديد للاتصال المباشر مع Binance Socket.
- **Matrix Subscription:** دعم الاشتراك في فريمات متعددة (Multi-Timeframe) لنفس العملة في آن واحد.
- **Auto-Detection:** النظام يكتشف تلقائياً الفريمات التي تحتاجها الاستراتيجيات ويشترك فيها.
- **Live Mission CLI:** سكربت `scripts/live_mission.py` للتحكم الكامل (Selection, Intervals).

#### 2. مصنع الاستراتيجيات (The Factory)
- **ArenaScript Compiler:** تحويل ملفات `.arena` إلى وكلاء Python تلقائياً.
- **The Validator:** دمجه مدقق أخطاء ذكي يمنع ترجمة الكود المعيب قبل دخوله النظام.
- **Developer Guide:** توثيق شامل للغة `docs/ARENASCRIPT_DEV_GUIDE.md`.

#### 3. التحقيق الجنائي المرن (Forensic Flexibility)
- دعم معاملات سطر الأوامر (`--days`, `--speed`, `--symbol`) في `forensic_mission.py`.
- لا حاجة لتعديل الكود يدوياً لتغيير سيناريو المحاكاة.

### 4. التنظيم السيادي (Sovereign Organization)
- **Project Restructuring:** تنظيف الجذر ونقل الملفات إلى `src/`, `scripts/`, `tests/`, `debug/`.
- **Organization Decree:** وثيقة `docs/ORGANIZATION_DECREE.md` لحماية الهيكلية.

---

## 🦅 الإصدار: v7.0.0 - The Two-Eyed King
**التاريخ:** 2026-01-19

تم ترقية النظام ليدعم التداول ثنائي الاتجاه (Bidirectional) والخروج الذكي، مع إصلاح جذري للمترجم.

### ⭐ الميزات الجديدة (New Features)
1.  **Bidirectional Logic:** جميع الاستراتيجيات (`SovereignLight`, `WhaleHunter`, etc.) تدعم الآن الشراء (`LONG`) والبيع (`SHORT`).
2.  **Smart Exit:** منطق مخصص للخروج (`EXIT`) بناءً على انعكاس الاتجاه أو أوامر الذكاء الاصطناعي.
3.  **Position Awareness:** الاستراتيجيات تدرك مركزها الحالي (`FLAT`, `Long`, `Short`) عبر `market.get_position()`.
4.  **Transpiler V6.1:** 
    - إصلاح تحويل `else if` -> `elif`.
    - دعم التعليقات العربية والرموز التعبيرية.
    - دعم استدعاءات `history` و `market`.

### 🛠️ الإصلاحات (Fixes)
- استعادة وتفعيل `JudicialAuditor` و `Conan` للرقابة الجنائية.
- إصلاح أخطاء التشغيل (`AttributeError`) في `LegacyBridges` و `AIBridge`.
- تفعيل نظام التوازن الذاتي المركزي (`WeightCoordinator`).

---

---

### 🛠️ الإصلاحات والتحسينات (Fixes & Improvements)
- **DataVault Integration:** دمج كامل لخزينة البيانات مع `SovereignReplayV2`.
- **Batch Archiving:** تحسين أداء `JudicialRecorder` لحفظ القضايا ودياً (Bulk Save).
- **Import Fixes:** إصلاح مسارات الاستيراد (`sys.path`) لجميع السكربتات المنقولة.
- **Logging:** تحسين تنسيق السجلات وفصل سجلات الوضع الحي `data/court_live`.

---

### 🔮 الرؤية المستقبلية (Future Vision)
- **Local LLM Bridge:** مساعد ذكي محلي لكتابة الاستراتيجيات.
- **Live Execution Executor:** تفعيل التداول الحقيقي (Real Orders) بدلاً من الورقي.

---

## 🗽 الإصدار: v7.1.0 - The Liberated Sovereign
**التاريخ:** 2026-01-19

تم تنفيذ "بروتوكول التحرير" (Liberation Protocol) للقضاء على نقاط الاختناق في النظام وضمان سرعة الاستجابة السيادية (Sovereign Latency).

### ⭐ الميزات الجديدة (New Features)
1.  **Async Judicial Vault:** تحويل قاعدة بيانات القضايا لتعمل بشكل غير متزامن (`aiosqlite`)، مما يمنع توقف النظام أثناء الأرشفة.
2.  **Dynamic Mizan:** نظام جديد للميزان يدعم تسجيل القضاة ديناميكياً (`mizan.register_judge`) وحساب النصاب المئوي.
3.  **Smart Gavel:** تحسين نواة المحكمة (`CourtKernel`) لاستخدام "المهلة الذكية" (Smart Timeout) بحد أقصى 5 ثوانٍ، مع الانطلاق الفوري عند اكتمال النصاب.

### 🛠️ الإصلاحات (Fixes)
- إصلاح تجميد النظام الناتج عن استخدام `sqlite3` التزامني في `JudicialVault`.
- إصلاح مشكلة النصاب الصوري (Hardcoded Quorum) التي كانت تمنع إضافة قضاة جدد.

---

## ⚖️ الإصدار: v7.2.0 - The Exiled Judge Protocol
**التاريخ:** 2026-01-22

تم تنفيذ "بروتوكول القاضي المنفي" (Exiled Judge Protocol) لكسر حالة الجمود في النظام الناتج عن غياب البيانات الزمنية.

### ⭐ الميزات الجديدة (New Features)
1.  **Exiled Judge Protocol:** 
    - عزل `OracleAgent` تماماً من النظام الحي.
    - ترقية `WaveJudge` للسلطة المطلقة (وزن 1.0) ليقود الجيش.
    - اعتماد استراتيجيات "القناص" (`HunterAccum`, `HunterAI`) كقوات النخبة.

### 🛠️ الإصلاحات الجوهرية (Critical Fixes)
- **The Core Fix:** تم تشخيص وعلاج علة في `BaseAgent.get_df()` كانت تحذف عمود `timestamp`، مما كان يسبب "الموت الصامت" للقاضي الموجي.
- **System Revival:** النظام الآن قادر على التنفيذ الحي، وتم تأكيد ذلك عبر محاكاة 6 ساعات بـ 41 صفقة ناجحة.

## ⚡ الإصدار: v8.0.0 - The Flash Sovereign
**التاريخ:** 2026-01-29

قفزة تاريخية في سرعة المحاكاة والاختبار التاريخي مع إصلاحات هيكلية للنظام الأساسي.

### ⭐ الميزات الجديدة (New Features)
1.  **Flashback V4 Vector Engine:** إطلاق محرك المحاكاة الشعاعي فائق السرعة (50x أسرع من V3).
2.  **Vector Replay:** تقنية الحقن المباشر (`Direct Injection`) للهروب من اختناقات ناقل الرسائل في بيئة المختبر.
3.  **Visual Progress:** إدماج `tqdm` لتتبع تقدم المحاكاة في كافة سكربتات V4.
4.  **Flexible Prosecution:** دعم القاضي `Judge_Sovereign_Sweep` كقائد للعمليات في محرك V4.

### 🛠️ الإصلاحات الجوهرية (Critical Fixes)
- **Core Bus Stability:** إصلاح خلل `asyncio` في ملف `bus_v2_multisymbol.py` الذي كان يسبب جمود النظام عند التعامل مع المشتركين المتزامنين.
- **Engine NameErrors:**
    - تصحيح نقص استيراد `datetime` في محرك `SwingMACD_v11`.
    - معالجة نقص تعريف `pbar` في `reign_flashback_v4.py`.
- **Logger Immunity:** تأمين دوال الـ Logger في `council.py` لتعمل في كافة بيئات الحقن.

### 🛡️ الصيانة (Maintenance)
- تفعيل بروتوكول النسخ الاحتياطي `.bac` للملفات الجوهرية (`Core`).
- تنظيف وتبسيط منطق الإغلاق (`Shutdown`) في محرك V4 لضمان سلامة العمليات.

---

</div>
