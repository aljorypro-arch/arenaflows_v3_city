"""
🧙‍♂️ معالج الساحة (Arena Wizard)
أداة سطر أوامر تفاعلية لتوليد استراتيجيات ArenaScript باستخدام الذكاء المحلي.

الاستخدام:
  python scripts/arena_wizard.py "استراتيجية تشتري عند تقاطع متوسطين 9 و 21"
"""
import sys
import os
import asyncio
import logging

# إضافة المسار الجذري
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.intelligence.ollama_bridge import LocalOllamaBridge

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ArenaWizard")

async def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/arena_wizard.py \"Your strategy description here\"")
        return

    description = sys.argv[1]
    print(f"🧙‍♂️ المعالج يفكر في طلبك: '{description}'...")
    
    bridge = LocalOllamaBridge(model="deepseek-coder:6.7b") # نفترض وجود هذا الموديل أو نستخدم الافتراضي
    
    # محاولة الاتصال
    print("🔌 جاري الاتصال بـ Ollama المحلي...")
    
    # للسرعة في حالة عدم وجود Ollama حقيقي، سنضع Timeout قصير أو نلتقط الخطأ
    try:
        # هنا سنحاول استدعاء حقيقي، وإذا فشل سنعرض رسالة توجيهية
        code = await bridge.generate_strategy(description)
        
        if code.startswith("Error"):
            print(f"⚠️ {code}")
            print("💡 تأكد من تشغيل Ollama محلياً: `ollama run deepseek-coder:6.7b`")
            print("--- Mock Generation for Demo ---")
            code = generate_mock_code(description)
        
        print("\n✨ تم توليد الاستراتيجية المقترحة:\n")
        print("="*40)
        print(code)
        print("="*40)
        
        # خيار الحفظ
        save = input("\n💾 هل تريد حفظها؟ (y/n): ")
        if save.lower() == 'y':
            name = input("اسم الملف (مثلاً MyStrat): ")
            path = f"src/strategies/{name}.arena"
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            print(f"✅ تم الحفظ في {path}")
            
    except Exception as e:
        print(f"❌ حدث خطأ غير متوقع: {e}")

def generate_mock_code(desc: str) -> str:
    """توليد كود مزيف للتجربة إذا كان Ollama غير متصل."""
    return f"""Strategy "WizardGen"
Timeframe: 5m

// Generated based on: {desc}
rsi_val := ta.rsi(close, 14)
ema_fast := ta.ema(close, 9)

if rsi_val < 30 then
    intent({{"action": "BUY", "confidence": 0.8, "basis": "{desc}"}})
else
    intent({{"action": "WAIT", "basis": "Holding"}})
"""

if __name__ == "__main__":
    asyncio.run(main())
