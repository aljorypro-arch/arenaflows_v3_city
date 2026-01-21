import asyncio
import os
import pandas as pd
from datetime import datetime, timedelta
from src.core.bus import MessageBus
from src.agents.chronos import ChronosGate
from src.agents.oracle_agent import OracleAgent
from src.agents.wave_judge import WaveJudge
from src.agents.strategy_whalehunter import WhaleHunterV2Agent
from src.agents.strategy_sontrust import TheSonTrustV2Agent
from src.agents.replay_agent import SovereignReplay
from src.simulator.exchange import SovereignExchange

async def run_3month_campaign():
    bus = MessageBus()
    
    # 1. إعداد المسارات والبيانات
    parquet_path = r"D:\SovereignCanvas\arenaflows\data\parquet_db\BTCUSDT_1m_FULL.parquet"
    
    # 2. إيقاظ الجيش السيادي
    exchange = SovereignExchange("SovereignEx", bus, initial_balance=3000.0)
    chronos = ChronosGate("Chronos", bus)
    oracle = OracleAgent("Oracle", bus)
    wave = WaveJudge("WaveJudge", bus)
    whale = WhaleHunterV2Agent("WhaleHunter", bus)
    sontrust = TheSonTrustV2Agent("SonTrust", bus)
    replay = SovereignReplay("ReplayEngine", bus, parquet_path)

    # 3. دورة الحياة السيادية
    await exchange.setup()
    await chronos.setup()
    await oracle.setup()
    await wave.setup()
    await whale.setup()
    await sontrust.setup()
    await replay.setup()

    # تشغيل الباص في الخلفية
    bus_task = asyncio.create_task(bus.start())

    print("\n" + "🏰" * 20)
    print("🚀 انطلاق حملة الأشهر الثلاثة السيادية")
    print("الرصيد الابتدائي: 3,000 USDT")
    print("🏰" * 20 + "\n")

    # 4. حساب نقطة البداية (منذ 3 أشهر من تاريخ اليوم)
    df = replay.df
    three_months_ago = datetime.now() - timedelta(days=90)
    
    # العثور على أول مؤشر يتجاوز تاريخ البداية
    # ملحوظة: البيانات التاريخية قد تكون بتوقيت UTC أو أرقام خام
    if isinstance(df['timestamp'].iloc[0], pd.Timestamp):
        start_idx = df[df['timestamp'] >= three_months_ago.replace(tzinfo=None)].index[0]
    else:
        # تحويل 3 أشهر للوقت بالمللي ثانية
        ts_ms = int(three_months_ago.timestamp() * 1000)
        start_idx = df[df['timestamp'] >= ts_ms].index[0]

    print(f"🌀 نقطة الدخول لطي الزمان: {pd.to_datetime(df['timestamp'].iloc[start_idx], unit='ms' if not isinstance(df['timestamp'].iloc[start_idx], pd.Timestamp) else None)}")
    print(f"🚀 السرعة: وضع التوربو السيادي (كحد أقصى للمواصفات)...")

    # 5. الانطلاق (سنقوم بمحاكاة 10,000 شمعة كمرحلة أولى لرؤية التفاعل، أو كامل الفترة)
    # ملاحظة: 3 أشهر دقيقة = 129,600 شمعة. سنحاكيها بسرعة فائقة.
    await replay.start_warp(start_idx=start_idx, limit=129600, speed=0.001)

    # 6. التقرير الختامي
    print("\n" + "📜" * 20)
    print("📊 التقرير الختامي للحملة")
    report = exchange.generate_detailed_report()
    for key, value in report.items():
        print(f"{key}: {value}")
    print("📜" * 20 + "\n")

    # إيقاف النظام بسلام
    await bus.stop()
    await bus_task

if __name__ == "__main__":
    asyncio.run(run_3month_campaign())
