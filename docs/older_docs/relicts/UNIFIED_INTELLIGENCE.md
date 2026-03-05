# 🧠 العقل السيادي الموحد (The Unified Sovereign Intelligence)

**تاريخ التوثيق:** 2026-02-08
**الحالة:** مفعل (Active)

## 1. المقدمة (Introduction)
في السابق، كان النظام يعاني من "تعدد الشخصيات" حيث كان كل من `Arena Wizard` و `Forge` يتصلان بنماذج الذكاء الاصطناعي بشكل منفصل وبمعايير مختلفة.
تم إصدار قرار سيادي بتوحيد جميع مصادر الذكاء تحت قيادة **المعماري (The Architect Agent)**.

## 2. الهيكلية الجديدة (The New Architecture)

```mermaid
graph TD
    User[المستخدم] -->|CLI| Wizard[Arena Wizard]
    User -->|Web| Forge[The Forge]
    
    Wizard -->|Direct Call| Architect[👷 Architect Agent]
    Forge -->|Direct Call| Architect
    
    Architect -->|Consults| Bible[📜 ArenaScript Bible]
    Architect -->|API| Ollama[🤖 Local LLM]
```

## 3. لماذا هذا التغيير؟ (Why?)
1.  **وحدة المصدر (Single Source of Truth):**
    *   سابقاً: المعالج قد يعطيك كوداً بأسلوب قديم، والمصنع بأسلوب جديد.
    *   الآن: الجميع يحصل على نفس الكود المستند إلى "الكتاب المقدس" (`ArenaScript_Bible.txt`).

2.  **الصيانة المركزية (Central Maintenance):**
    *   إذا أردنا تغيير الـ Prompt أو الموديل، نغيره في مكان واحد فقط (`ArchitectAgent`).

## 4. المكونات (Components)

### أ. المعماري (`src/agents/architect_agent.py`)
هو العقل المدبر. يحتوي على دالة `ask_architect()` التي تستقبل النية (Intent) وتعيد الكود الجاهز.

### ب. الساحر (`scripts/arena_wizard.py`)
أصبح مجرد واجهة سطر أوامر (CLI Frontend) ترسل الطلب للمعماري وتعرض النتيجة.

### ج. المصنع (`src/core/web_server.py`)
واجهة الويب (`/forge/chat`) لم تعد تفكر بنفسها، بل تمرر السؤال للمعماري.

## 5. قرار دائم (Perpetual Decree)
> 🚫 **يمنع منعاً باتاً** إنشاء أي أداة تتصل بـ OpenAI أو Ollama مباشرة لتوليد استراتيجيات.
> ✅ **يجب** دائماً المرور عبر `ArchitectAgent`.

---
*تم الختم بالخاتم السيادي.*
