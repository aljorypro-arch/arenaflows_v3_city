"""
🏗️ اختبار تدفق المعماري (Architect Flow Test)
-------------------------------------------
يتحقق هذا الملف من قدرة 'الوكيل المعماري' (Architect Agent) على استقبال 
طلبات بناء الاستراتيجيات، وتصميمها، ثم تصنيعها كملفات Arena و Python جاهزة للتداول.
"""
import asyncio
import logging
import os
from src.core.bus import MessageBus, ArenaEvent
from src.agents.architect_agent import ArchitectAgent

# إعداد اللوجر
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("TestRunner")

async def test_architect_flow() -> None:
    """
    اختبار دورة الحياة الكاملة لبناء استراتيجية جديدة.
    
    تقوم الدالة بمحاكاة رد Ollama (Mocking) لاختبار قدرة المصنع على تحويل 
    النصوص إلى كود برمجي وملفات هيكلية (.arena).
    """
    print("🏗️ بدء اختبار المعماري (Architect Flow Test)...")
    
    # 1. إعداد البيئة
    bus = MessageBus()
    architect = ArchitectAgent("Architect_V2", bus)
    
    # 🧠 MOCKING OLLAMA: نخدع المعماري وكأن Ollama رد عليه
    # لأننا نريد اختبار "المصنع" والتكامل، وليس الذكاء الاصطناعي الآن
    async def mock_draft(intent: str, name: str) -> str:
        """
        محاكاة دالة التصميم (Drafting) لتجنب استدعاء الذكاء الاصطناعي الحقيقي أثناء الاختبار.
        
        Args:
            intent (str): النية أو الوصف المطلوب للاستراتيجية.
            name (str): الاسم المقترح للاستراتيجية.
            
        Returns:
            str: كود PineScript/Arena المحاكى.
        """
        print(f"🤖 [MOCK] Generating Strategy: {name}")
        return f"""
Strategy {name}
Timeframe: 1h

// Logic
val := ta.rsi(close, 14)

if val > 50:
    verdict(action="BUY", confidence=0.8, basis="Mock Reason")
else:
    verdict(action="SELL", confidence=0.8, basis="Mock Exit")
"""
    # استبدال الدالة الأصلية بالـ Mock
    architect._draft_strategy = mock_draft
    
    # تشغيل الوكيل
    await architect.setup()
    bus_task = asyncio.create_task(bus.start())
    
    # 2. إرسال طلب بناء
    print("📨 إرسال طلب بناء استراتيجية 'MockBeast'...")
    await bus.publish("architect.request", {
        "intent": "Create a test strategy that buys on red candles.",
        "name": "MockBeast"
    }, sender="TEST")
    
    # انتظار المعالجة
    await asyncio.sleep(5)
    
    # 3. التحقق من النتائج
    arena_path = "src/strategies/codeArena/MockBeast.arena"
    py_path = "src/strategies/MockBeast.py"
    
    if os.path.exists(arena_path):
        print(f"✅ تم إنشاء ملف Arena بنجاح: {arena_path}")
    else:
        print(f"❌ فشل إنشاء ملف Arena!")
        
    if os.path.exists(py_path):
        print(f"✅ تم تصنيع ملف Python بنجاح: {py_path}")
    else:
        print(f"❌ فشل تصنيع ملف Python! (ربما المصنع لم يعمل؟)")

    # تنظيف
    await bus.stop()
    await bus_task
    print("🏁 انتهى الاختبار.")

if __name__ == "__main__":
    asyncio.run(test_architect_flow())
