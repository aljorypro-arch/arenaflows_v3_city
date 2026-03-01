import asyncio
import logging
import os
import subprocess
from typing import Dict

import polars as pl
from src.core.bus import MessageBus, ArenaEvent
from src.agents.architect_agent import ArchitectAgent
from src.domain.strategies.base import StrategyBase
from src.plugins.risk_manager.agent import RiskManagerAgent
from src.plugins.court.agent import CourtKernelAgent
from src.domain.market.streams.binance_stream import BinanceKlineStream

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

logger = logging.getLogger("TestRunner")

def run_forensic(context: Dict) -> Dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    # Default to FULL_RECONSTRUCTION if no mode is provided
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    async def test_architect_flow() -> None:
        print("🏗️ بدء اختبار المعماري (Architect Flow Test)...")
        
        bus = MessageBus()
        architect = ArchitectAgent("Architect_V2", bus)
        
        # Mocking Ollama
        async def mock_draft(intent: str, name: str) -> str:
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
        architect._draft_strategy = mock_draft
        
        await architect.setup()
        bus_task = asyncio.create_task(bus.start())
        
        print("📨 إرسال طلب بناء استراتيجية 'MockBeast'...")
        await bus.publish("architect.request", {
            "intent": "Create a test strategy that buys on red candles.",
            "name": "MockBeast"
        }, sender="TEST")
        
        await asyncio.sleep(5)
        
        arena_path = os.path.join(project_root, "src/strategies/codeArena/MockBeast.arena")
        py_path = os.path.join(project_root, "src/strategies/MockBeast.py")
        
        if os.path.exists(arena_path):
            print(f"✅ تم إنشاء ملف Arena بنجاح: {arena_path}")
        else:
            print(f"❌ فشل إنشاء ملف Arena!")
            
        if os.path.exists(py_path):
            print(f"✅ تم تصنيع ملف Python بنجاح: {py_path}")
        else:
            print(f"❌ فشل تصنيع ملف Python! (ربما المصنع لم يعمل؟)")
        
        await bus.stop()
        await bus_task
        print("🏁 انتهى الاختبار.")
    
    asyncio.run(test_architect_flow())
    
    return {"status": "success", "message": "Test completed."}

if __name__ == "__main__":
    run_forensic({})