import asyncio
import os
import sys
import importlib.util
from src.compiler.transpiler import ArenascriptTranspiler
from src.core.bus import MessageBus

class SovereignRunner:
    """
    محرك التشغيل السيادي.
    المسؤول عن تحويل النصوص إلى وكلاء أحياء.
    """
    def __init__(self, bus: MessageBus):
        self.bus = bus
        self.transpiler = ArenascriptTranspiler()

    async def deploy_strategy(self, strategy_path: str):
        """ترجمة وتشغيل استراتيجية من ملف .arena"""
        strategy_name = os.path.basename(strategy_path).replace(".arena", "")
        
        with open(strategy_path, "r", encoding="utf-8") as f:
            script_code = f.read()

        # 1. الترجمة إلى بايثون
        python_code = self.transpiler.transpile(strategy_name, script_code)
        
        # 2. حفظ الملف المترجم كوكيل مؤقت
        agent_file = f"D:/SovereignCanvas/arenaflows_v2_city/src/agents/strategy_{strategy_name.lower()}.py"
        with open(agent_file, "w", encoding="utf-8") as f:
            f.write(python_code)
        
        print(f"✅ تم ترجمة الاستراتيجية [{strategy_name}] بنجاح إلى وكيل سيادي.")
        return agent_file

# اختبار التشغيل والاندماج
async def main():
    from src.agents.market_hunter import MarketHunter
    from src.court.kernel import CourtKernel
    from src.simulator.exchange import SovereignExchange
    
    bus = MessageBus()
    runner = SovereignRunner(bus)
    
    # 1. ترجمة الاستراتيجية في الموقع
    await runner.deploy_strategy("D:/SovereignCanvas/arenaflows_v2_city/src/strategies/SovereignLight.arena")
    
    # 2. تشغيل المكونات الأساسية (الجيش)
    hunter = MarketHunter("Hunter", bus)
    court = CourtKernel("HighCourt", bus)
    exchange = SovereignExchange("SimExchange", bus)
    
    await hunter.run()
    await court.run()
    await exchange.run()
    
    # محاكاة نبض النظام
    bus_task = asyncio.create_task(bus.start())
    print("\n⚔️ الساحة مفتوحة الآن.. الاستراتيجية تترصد..")
    
    await asyncio.sleep(5)
    await bus.stop()
    bus_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())
