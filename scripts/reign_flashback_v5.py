"""
⚡👑 الوميض المرتد - الإصدار الخامس (Flashback V5 Sovereign)
محرك فائق السرعة مع Judge_Sovereign_SwingMACD الجديد.

UPGRADES FROM V4:
- SwingMACD_Sovereign (21x faster than v10)
- Judge_Sovereign_SwingMACD (Multi-signal confirmation)
- Enhanced reporting with divergence & wave data
"""
import asyncio
import logging
import sys
import os
from datetime import datetime, timedelta
import json
from tqdm import tqdm

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judge_loader import JudgeLoader
from scripts.reign_flashback_v3 import VisualReaper  # Reuse UI logic

logger = logging.getLogger("FlashbackV5")
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


async def main():
    """
    👑 Flashback V5 - The Ultimate Sovereign Edition
    
    Features:
    - SwingMACD_Sovereign engine (21x faster)
    - Judge_Sovereign_SwingMACD (multi-signal AI)
    - Enhanced reporting with waves & divergences
    """
    
    # 🏹 سرعة الفلاش باك السيادي (أقصى سرعة ممكنة)
    TIME_WARP_SPEED = 10000  # 100x faster than V3
    
    bus = MessageBus()
    # ⚠️ FLASHBACK: ملفات منفصلة عن Live
    karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
    reaper = VisualReaper(symbol="BTCUSDT")
    
    # 1. تحميل مجلس القضاة السيادي (The Council)
    strategies_path = "src/strategies"
    all_judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    # تفعيل الفريق الخاص (The Spec Ops Team)
    target_judges = ["Judge_Sovereign_SeedGI", "Judge_Sovereign_Math", "Judge_Sovereign_SwingMACD"]
    judges = [j for j in all_judges if j.name in target_judges]
    
    if not judges:
        logger.warning("⚠️ Spec Ops judges not found, falling back to trinity...")
        trinity_names = ["Judge_Sovereign_Radar", "Judge_Sovereign_Geometry", "Judge_Sovereign_Quality"]
        judges = [j for j in all_judges if j.name in trinity_names]
        
        if not judges:
            logger.error("❌ No judges available!")
            return
    
    # ترقية القضاة للمحرك السيادي (Vectorized Pipeline)
    from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign
    for j in judges:
        if j.name != "Judge_Sovereign_SwingMACD" and hasattr(j, 'engine'):
            j.engine = SwingMACD_Sovereign()
            logger.info(f"⚔️ Judge {j.name} upgraded with SOVEREIGN ENGINE.")
    
    # 🎯 المرحلة الحاسمة: الحساب المسبق للمؤشرات (Vectorized Pre-computation)
    # هذا يضمن سرعة لحظية أثناء المحاكاة
    replay = SovereignReplay("Chronos_Sovereign", bus, symbol="BTCUSDT", timeframe="5m")
    # تحميل البيانات أولاً للحساب
    await replay.load_data(start_date=datetime(2026, 1, 24), max_candles=1000)
    
    for j in judges:
        if hasattr(j, 'pre_compute_indicators'):
            logger.info(f"🧬 Vectorizing indicators for {j.name}...")
            j.pre_compute_indicators(replay.data)

    # 2. المحاكي والبوابات
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, executor_live=None, executor_sim=simulator, mode="DEMO", leverage=5.0)
    
    # ⚠️ FLASHBACK: قاعدة بيانات منفصلة
    recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v5_main.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 4. Enhanced trigger with Bus Bypass Fix (Manual Injection)
    candle_count = 0
    signal_count = {'LONG': 0, 'SHORT': 0, 'WAIT': 0, 'EXIT': 0}
    
    async def sovereign_trigger(event):
        nonlocal candle_count
        # دعم الإدخال المباشر والرسائل
        p = event.payload if hasattr(event, 'payload') else event
        current_sim_time = datetime.fromisoformat(p['timestamp'])
        current_price = float(p['close'])
        
        # تسجيل البيانات للرؤية
        reaper.add_kline(p)
        
        # مزامنة السعر
        simulator.current_prices["BTCUSDT"] = current_price
        
        # ⚔️ Manual Data Injection (Bus Bypass Fix)
        # نغذي القضاة يدوياً لأن نمط Warp يتجاوز ناقل الرسائل لترشيد الأداء
        from src.core.bus import ArenaEvent
        fake_event = ArenaEvent(priority=1, topic="market.ohlcv", payload=p, sender="Chronos_Sovereign")
        for j in judges:
            await j.on_market_ohlcv_sync(fake_event)
            
        # انعقاد المجلس لإصدار الحكم
        await council.convene({"BTCUSDT": current_price}, position=None)
        
        # التقاط القرار للتقرير
        member_votes = []
        for v in council.last_votes:
            member_votes.append({
                "judge": v.judge_name, 
                "direction": v.direction,
                "confidence": v.confidence, 
                "comment": v.comment
            })
        
        # Count signals
        judgment = council.last_judgment
        if judgment and 'direction' in judgment:
            direction = judgment['direction']
            if direction in signal_count:
                signal_count[direction] += 1
        
        reaper.add_judgment({
            "timestamp": p['timestamp'], 
            "price": current_price,
            "judgment": judgment, 
            "votes": member_votes
        })
        
        candle_count += 1
    
    bus.subscribe("market.ohlcv", sovereign_trigger)
    
    # 5. تشغيل الطيران
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(simulator.run()),
        asyncio.create_task(replay.run())
    ]
    for j in judges:
        tasks.append(asyncio.create_task(j.run()))
    
    # 6. إعدادات المحاكاة
    start_date = datetime(2026, 1, 24, 0, 0, 0)
    total_samples = 1000
    
    print("=" * 80)
    print("👑⚡ FLASHBACK V5 - SOVEREIGN EDITION")
    print("=" * 80)
    
    # Announce output files
    print("\n📁 OUTPUT FILES:")
    print(f"   📊 JSON Reports: docs/REPORTS/flashback_v5_*_[timestamp].json")
    print(f"   📈 Karma Ledger: data/karma_ledger_flashback.json")
    print(f"   🗄️  Case Database: data/court_flashback/flashback_v5_main.db")
    print("=" * 80)
    
    print(f"\n📊 Configuration:")
    print(f"   Symbol: BTCUSDT")
    print(f"   Timeframe: 5m")
    print(f"   Start Date: {start_date}")
    print(f"   Candles: {total_samples}")
    print(f"   Warp Speed: {TIME_WARP_SPEED}x")
    print(f"   Judges: {', '.join([j.name for j in judges])}")
    print("=" * 80)
    
    # تعريف مؤشر التقدم
    pbar = tqdm(total=total_samples, desc="👑 Flashback V5 Sovereign", unit="candles")
    
    # الاشتراك لتحديث الـ pbar
    bus.subscribe("market.ohlcv", lambda e: pbar.update(1))
    
    logger.info("🚀 Starting Sovereign Warp...")
    
    # 7. تشغيل المحاكاة
    await replay.start_warp(
        speed=TIME_WARP_SPEED,
        start_date=start_date,
        max_candles=total_samples
    )
    
    pbar.close()
    
    # 8. تصدير التقرير المحسّن
    print("\n" + "=" * 80)
    print("📊 SIMULATION RESULTS")
    print("=" * 80)
    print(f"✅ Candles Processed: {candle_count}")
    print(f"📈 Signals Generated:")
    print(f"   LONG:  {signal_count['LONG']}")
    print(f"   SHORT: {signal_count['SHORT']}")
    print(f"   EXIT:  {signal_count['EXIT']}")
    print(f"   WAIT:  {signal_count['WAIT']}")
    
    # Get final balance
    final_balance = simulator.balance
    pnl = final_balance - 3000.0
    pnl_pct = (pnl / 3000.0) * 100
    
    print(f"\n💰 Financial Results:")
    print(f"   Initial Balance: $3,000.00")
    print(f"   Final Balance:   ${final_balance:.2f}")
    print(f"   PnL:             ${pnl:+.2f} ({pnl_pct:+.2f}%)")
    print("=" * 80)
    
    # تصدير التقرير
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = reaper.export(f"docs/REPORTS/flashback_v5_sovereign_{timestamp}.json")
    
    # Enhanced report with metadata
    enhanced_report = {
        "version": "V5_Sovereign",
        "timestamp": timestamp,
        "configuration": {
            "symbol": "BTCUSDT",
            "timeframe": "15m",
            "start_date": start_date.isoformat(),
            "total_candles": total_samples,
            "warp_speed": TIME_WARP_SPEED,
            "judges": [j.name for j in judges]
        },
        "results": {
            "candles_processed": candle_count,
            "signals": signal_count,
            "initial_balance": 3000.0,
            "final_balance": final_balance,
            "pnl": pnl,
            "pnl_percentage": pnl_pct
        },
        "report_file": report_file
    }
    
    # Save enhanced report
    enhanced_report_file = f"docs/REPORTS/flashback_v5_summary_{timestamp}.json"
    os.makedirs(os.path.dirname(enhanced_report_file), exist_ok=True)
    with open(enhanced_report_file, 'w') as f:
        json.dump(enhanced_report, f, indent=2)
    
    # Display all created files with absolute paths
    print("\n" + "=" * 80)
    print("📁 CREATED FILES:")
    print("=" * 80)
    
    print(f"\n📊 Detailed Report:")
    print(f"   {os.path.abspath(report_file)}")
    print(f"   → Full simulation data with all judgments")
    
    print(f"\n📊 Summary Report:")
    print(f"   {os.path.abspath(enhanced_report_file)}")
    print(f"   → Quick overview with key metrics")
    
    print(f"\n📈 Karma Ledger:")
    print(f"   {os.path.abspath('data/karma_ledger_flashback.json')}")
    print(f"   → Judge weights updated based on performance")
    
    print(f"\n🗄️  Case Database:")
    print(f"   {os.path.abspath('data/court_flashback/flashback_v5_main.db')}")
    print(f"   → SQLite database with all case records")
    
    print("\n🏁 FLASHBACK V5 COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    
    # Cleanup
    for t in tasks:
        t.cancel()
    await bus.stop()


if __name__ == "__main__":
    asyncio.run(main())
