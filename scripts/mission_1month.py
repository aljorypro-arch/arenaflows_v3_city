import asyncio
import os
import pandas as pd
from datetime import datetime, timedelta
from src.core.bus import MessageBus
from src.agents.chronos import ChronosGate
from src.agents.oracle_agent import OracleAgent
from src.agents.wave_judge import WaveJudge
from src.agents.replay_agent import SovereignReplay
from src.simulator.exchange import SovereignExchange
from src.agents.judicial_recorder import JudicialRecorder
from src.agents.strategy_whalehunter import Strategy_WhaleHunter
from src.agents.strategy_sontrust import Strategy_SonTrust

async def run_1month_mission():
    bus = MessageBus()
    
    # 1. إعداد المسارات
    parquet_path = r"D:\SovereignCanvas\arenaflows\data\parquet_db\BTCUSDT_1m_FULL.parquet"
    log_path = r"D:\SovereignCanvas\arenaflows_v2_city\court_legacy_mission.json"
    
    # 2. إيقاظ المنظومة السيادية
    exchange = SovereignExchange("SovereignEx", bus, initial_balance=3000.0)
    chronos = ChronosGate("Chronos", bus)
    oracle = OracleAgent("Oracle", bus)
    wave = WaveJudge("WaveJudge", bus)
    recorder = JudicialRecorder("Archivist", bus, log_path)
    
    # الاستراتيجيات
    whale = Strategy_WhaleHunter("WhaleHunter", bus)
    sontrust = Strategy_SonTrust("SonTrust", bus)

    # 3. التشغيل
    await exchange.setup()
    await chronos.setup()
    await oracle.setup()
    await wave.setup()
    await whale.setup()
    await sontrust.setup()
    await recorder.setup()
    replay_instance = SovereignReplay("ReplayEngine", bus, parquet_path)
    await replay_instance.setup()

    bus_task = asyncio.create_task(bus.start())

    print("\n" + "🛡️" * 20)
    print("🚀 انطلاق حملة الشهر الواحد السيادية")
    print("الرصيد الابتدائي: 3,000 USDT | نظام الضخ المجدول: فعال")
    print("🛡️" * 20 + "\n")

    # 4. اختيار الزمن: آخر 30 يوماً
    full_df_preview = pd.read_parquet(parquet_path, columns=['timestamp'])
    last_idx = len(full_df_preview) - 1
    # شهر واحد = 30 يوم * 24 ساعة * 60 دقيقة = 43200 دقيقة
    start_idx = max(0, last_idx - 43200)
    del full_df_preview

    # 5. الانطلاق (بسرعة 0.05 ثانية لكل دقيقة لرؤية التفاعل بوضوح دون تأخير ضخم)
    await replay_instance.start_warp(start_idx=start_idx, limit=43200, speed=0.01)

    # 6. الخاتمة
    recorder.finalize()
    print("\n" + "⚖️" * 20)
    print("📊 التقرير المالي والقضائي")
    report = exchange.generate_detailed_report()
    for key, value in report.items():
        print(f"{key}: {value}")
    print(f"🎬 تم حفظ السجلات في: {log_path}")
    print("⚖️" * 20 + "\n")

    await bus.stop()
    await bus_task

if __name__ == "__main__":
    asyncio.run(run_1month_mission())
