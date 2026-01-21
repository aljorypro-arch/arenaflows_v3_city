import asyncio
import os
from src.core.bus import MessageBus
from src.agents.chronos import ChronosGate
from src.agents.oracle_agent import OracleAgent
from src.agents.wave_judge import WaveJudge
from src.agents.replay_agent import SovereignReplay

async def run_sovereign_warp():
    bus = MessageBus()
    
    # 1. إعداد الثالوث والآلة
    parquet_path = r"D:\SovereignCanvas\arenaflows\data\parquet_db\BTCUSDT_1m_FULL.parquet"
    
    chronos = ChronosGate("Chronos", bus)
    oracle = OracleAgent("Oracle", bus)
    wave = WaveJudge("WaveJudge", bus)
    replay = SovereignReplay("ReplayEngine", bus, parquet_path)

    # 2. التشغيل والبدء
    await chronos.setup()
    await oracle.setup()
    await wave.setup()
    await replay.setup()

    # تشغيل الباص في الخلفية
    bus_task = asyncio.create_task(bus.start())

    print("\n" + "="*50)
    print("🚀 إطلاق عملية طيّ الزمان السيادي (Sovereign Time Warp)")
    print("="*50 + "\n")

    # 3. بدء طيّ الزمان (ضخ 50 شمعة تاريخية بسرعة 0.5 ثانية)
    # سنبدأ من نقطة عشوائية أو من البداية
    await replay.start_warp(start_idx=1000, limit=50, speed=0.5)

    # إيقاف النظام بسلام
    await asyncio.sleep(2)
    await bus.stop()
    await bus_task

if __name__ == "__main__":
    asyncio.run(run_sovereign_warp())
