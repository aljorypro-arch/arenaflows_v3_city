import asyncio
import logging
import sys
import os
import pandas as pd
from datetime import datetime, timedelta
import json
from tqdm import tqdm

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court2.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judge_loader import JudgeLoader
from src.court2.judges.trend import Judge_Trend
from src.court2.judges.market_maker import Judge_MarketMaker
from src.court2.data_warehouse import warehouse

# إعداد السجلات
logger = logging.getLogger("SovereignAuditFlashback")
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(name)s | %(levelname)s | %(message)s')

async def main():
    print("=" * 80)
    print("👑 Sovereign Audit Flashback (New Era Verification) ⚖️")
    print("=" * 80)

    # 1. إعداد البنية التحتية
    bus = MessageBus()
    karma = KarmaLedger(storage_path="data/karma_ledger_flashback_audit.json")
    
    # 2. تحميل القضاة (Spec Ops Team)
    strategies_path = os.path.join(os.path.dirname(__file__), "..", "src", "strategies", "active")
    plugin_judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    # اختيار قاضي الـ SwingMACD بعد عزل Fusion
    primary_judge = next((j for j in plugin_judges if j.name == "Judge_Sovereign_SwingMACD"), None)
    
    if not primary_judge:
        print("❌ Judge_Sovereign_SwingMACD not found!")
        return

    # تشكيل المجلس V2
    judges = [
        primary_judge,
        Judge_Trend(weight=4.5),
        Judge_MarketMaker(weight=3.5)
    ]

    
    print(f"⚔️ Spec Ops Team Activated for Backtest: {[getattr(j, 'name', 'CoreJudge') for j in judges]}")

    # 3. إعداد المحاكي والبيانات
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0)
    gate = SovereignGate(bus, None, simulator, mode="PAPER", leverage=5.0)
    
    # قاعدة بيانات منفصلة للتدقيق
    recorder = JudicialRecorderDB(db_path="data/court_flashback/audit_v2_new_era.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 4. محرك الإعادة (Replay)
    symbol = "BTCUSDT"
    timeframe = "5m"
    replay = SovereignReplay("Chronos_Audit", bus, symbol=symbol, timeframe=timeframe)
    
    # 5. منطق الحقن المباشر (The Audit Trigger)
    candle_count = 0
    
    async def audit_trigger(payload):
        nonlocal candle_count
        # 1. تحديث المستودع (هام جداً للقضاة V2)
        warehouse.update_candle(payload)
        
        # 2. تحديث المحاكي
        price = float(payload['close'])
        simulator.current_prices[symbol] = price
        
        # 3. تغذية القضاة الملحقات (Plugin Judges) بالبيانات التاريخية
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_Audit")
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)
        
        # 4. انعقاد المجلس (The V2 Convene)
        # ملاحظة: CouncilSession V2 يتوقع قاموس أسعار
        await council.convene({symbol: price}, position=None)
        
        candle_count += 1

    # 6. إعدادات المحاكاة
    # سنختبر الـ 3 أيام الماضية لضمان وجود بيانات كافية
    start_date = datetime.now() - timedelta(days=3)
    max_candles = 500
    
    print(f"\n📊 Audit Configuration:")
    print(f"   Start Date: {start_date.strftime('%Y-%m-%d')}")
    print(f"   Max Candles: {max_candles}")
    print(f"   Database: data/court_flashback/audit_v2_new_era.db")
    print("=" * 80)

    pbar = tqdm(total=max_candles, desc="⚖️ Sovereign Audit", unit="candles")
    
    # الاشتراك لتحديث pbar
    bus.subscribe("market.ohlcv", lambda e: pbar.update(1))

    # 7. الطيران
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(simulator.run())
    ]
    for j in judges:
        if hasattr(j, 'run'):
            tasks.append(asyncio.create_task(j.run()))

    await replay.start_warp(
        speed=0, # أقصى سرعة
        start_date=start_date,
        max_candles=max_candles,
        on_candle_sync=audit_trigger
    )

    pbar.close()
    print(f"\n✅ Audit Completed: {candle_count} candles processed.")
    
    # تنظيف
    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(main())
