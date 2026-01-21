import asyncio
from src.core.bus import MessageBus
from src.agents.chronos import ChronosGate
from src.agents.oracle_agent import OracleAgent
from src.agents.wave_judge import WaveJudge

async def run_london_simulation():
    bus = MessageBus()
    
    # 1. إيقاظ الثالوث
    chronos = ChronosGate("Chronos", bus)
    oracle = OracleAgent("Oracle", bus)
    wave = WaveJudge("WaveJudge", bus)
    
    await chronos.setup()
    await oracle.setup()
    await wave.setup()

    print("\n--- 🚀 بدء محاكاة 'عاصفة لندن السيادية' ---")

    # 2. قفزة الزمن: لننتقل للساعة 10:00 بتوقيت لندن
    await bus.publish("chronos.set_sim_time", {"time": "10:00"}, sender="GOD_MODE")
    await asyncio.sleep(0.1)

    # 3. تهيئة البيئة: سعر مرتفع لرفع انحياز قاضي الموجات
    await bus.publish("market.price_update", {"price": 44000}, sender="MARKET")
    await asyncio.sleep(0.1)

    # 4. ضخ "ضربة الملك" (CRT) + انفجار في الحجم (Volume) ليرصده صائد الحيتان
    print("📡 ضخ نمط الاختراق السيادي...")
    # شمعة أم
    await bus.publish("market.ohlcv", {"open": 43000, "high": 43100, "low": 42000, "close": 42100, "volume": 100}, sender="MARKET")
    # شمعة داخلية
    await bus.publish("market.ohlcv", {"open": 42200, "high": 42800, "low": 42300, "close": 42500, "volume": 50}, sender="MARKET")
    # شمعة الهجوم (الضربة) + حجم ضخم (1000)
    await bus.publish("market.ohlcv", {"open": 42600, "high": 43500, "low": 42500, "close": 43200, "volume": 1000}, sender="MARKET")

    await asyncio.sleep(1)
    print("\n--- ✅ انتهت المحاكاة. هل رأيت كيف فتح كرونوس البوابة للأوراكل ليصطاد؟ ---")

if __name__ == "__main__":
    asyncio.run(run_london_simulation())
