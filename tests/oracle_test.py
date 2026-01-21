import asyncio
from src.core.bus import MessageBus
from src.agents.oracle_agent import OracleAgent

async def run_oracle_test():
    bus = MessageBus()
    oracle = OracleAgent("OracleBrain", bus)
    await oracle.setup()

    # محاكاة نمط CRT (ضربة الملك)
    # 1. شمعة أم كبيرة (A) هابطة
    await bus.publish("market.ohlcv", {"open": 43000, "high": 43100, "low": 42000, "close": 42100}, sender="TEST_FEED")
    # 2. شمعة داخلية (B)
    await bus.publish("market.ohlcv", {"open": 42200, "high": 42800, "low": 42300, "close": 42500}, sender="TEST_FEED")
    # 3. شمعة الاختراق (C) "ضربة الملك"
    await bus.publish("market.ohlcv", {"open": 42600, "high": 43500, "low": 42500, "close": 43200}, sender="TEST_FEED")

    print("--- تم ضخ نمط 'ضربة الملك' لمستشار الأوراكل ---")
    await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(run_oracle_test())
