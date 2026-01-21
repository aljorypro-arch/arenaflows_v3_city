import asyncio
import sys
import os

# إضافة مسار المشروع للـ PYTHONPATH
sys.path.append(os.getcwd())

from src.core.ai_bridge import AIBridge

async def test_sovereign_mind():
    bridge = AIBridge()
    print("📢 محاولة الاتصال بالعقل السيادي (Ollama)...")
    
    market_context = {
        "symbol": "BTCUSDT",
        "current_price": 95000,
        "rsi": 75,
        "trend": "BULLISH"
    }
    
    prompt = "BTC at 95k with RSI 75. What is your verdict?"
    
    result = await bridge.ask(prompt, market_context)
    
    print("\n--- 🧠 استجابة العقل السيادي (Smart Object) ---")
    # الوصول عبر النقطة كما يتوقع المولد البرمجي
    print(f"🏛️ القرار: {result.verdict}")
    print(f"💬 التعليل: {result.reasoning}")
    print(f"📊 الدليل: {result.evidence}")
    print("-" * 30)

if __name__ == "__main__":
    asyncio.run(test_sovereign_mind())
