"""
🧙‍♂️ معالج الساحة (Arena Wizard) - V2 (Unified)
أداة سطر أوامر تفاعلية لتوليد استراتيجيات ArenaScript باستخدام "المعماري" (Architect Agent).
يضمن هذا الإصدار استخدام "الكتاب المقدس" وعدم حدوث تضارب في الكود.

الاستخدام:
  python scripts/arena_wizard.py "استراتيجية تشتري عند تقاطع متوسطين 9 و 21"
"""
import sys
import os
import asyncio
import logging

# إضافة المسار الجذري
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.core.bus import MessageBus
from src.agents.architect_agent import ArchitectAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ArenaWizard")

async def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/arena_wizard.py \"Your strategy description here\"")
        return

    description = sys.argv[1]
    print(f"🧙‍♂️ المعالج ينقل طلبك للمعماري: '{description}'...")
    
    # تهيئة المعماري (يستخدم الناقل الصامت هنا)
    bus = MessageBus() 
    architect = ArchitectAgent("WizardBot", bus)
    
    try:
        print("🔌 جاري الاتصال بالمعماري (The Architect)...")
        
        # استدعاء المعماري مباشرة
        # سيقوم المعماري بقراءة "الكتاب المقدس" وتوليد كود مطابق للمواصفات
        code = await architect.ask_architect(description, name="WizardGenerated")
        
        if not code or code.startswith("Error"):
            print(f"⚠️ فشل المعماري في التوليد: {code}")
            return
        
        print("\n✨ تم استلام المخطط الهندسي من المعماري:\n")
        print("="*40)
        print(code)
        print("="*40)
        
        # خيار الحفظ
        save = input("\n💾 هل تريد حفظها؟ (y/n): ")
        if save.lower() == 'y':
            name = input("اسم الملف (مثلاً MyStrat): ")
            path = f"src/strategies/codeArena/{name}.arena"
            
            # التأكد من وجود المجلد
            os.makedirs(os.path.dirname(path), exist_ok=True)
            
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            print(f"✅ تم الحفظ في {path}")
            print("🚀 يمكنك الآن تجميعها باستخدام المصنع أو عبر Forge.")
            
    except Exception as e:
        print(f"❌ حدث خطأ غير متوقع: {e}")

if __name__ == "__main__":
    asyncio.run(main())
