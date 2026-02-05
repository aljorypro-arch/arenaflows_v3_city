"""
⚡ الوميض المرتد - الإصدار الرابع (Flashback V4 Vector)
محرك فائق السرعة لصقل منطوق القضاة.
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

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judge_loader import JudgeLoader
from scripts.reign_flashback_v3 import VisualReaper # Reuse UI logic

logger = logging.getLogger("FlashbackV4")

async def main():
    # 🏹 سرعة الفلاش باك الـ Vector (مضاعفة 50 مرة عن V3)
    TIME_WARP_SPEED = 5000 
    
    bus = MessageBus()
    # ⚠️ FLASHBACK: ملفات منفصلة عن Live
    karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
    reaper = VisualReaper(symbol="BTCUSDT")
    
    # 1. تحميل قضاة مجلس الوميض الجديد (The Tri-Council)
    strategies_path = "src/strategies"
    all_judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    # ترقية المساعدين إلى قضاة سياديين
    trinity_names = ["Judge_Sovereign_Radar", "Judge_Sovereign_Geometry", "Judge_Sovereign_Quality"]
    judges = [j for j in all_judges if j.name in trinity_names]
    
    if not judges:
        logger.error("❌ Failed to reach the Tri-Council. Check strategy files.")
        return
    
    # تحويل القاضي لاستخدام محرك Vector الحارق
    from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector
    for j in judges:
        if hasattr(j, 'engine'):
            j.engine = SwingMACD_Vector()
            logger.info(f"⚔️ Judge {j.name} upgraded with VECTOR ENGINE.")

    # 2. المحاكي والبوابات
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, executor_live=None, executor_sim=simulator, mode="DEMO", leverage=5.0)
    # ⚠️ FLASHBACK: قاعدة بيانات منفصلة
    recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v4.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 3. محرك البث المتجه
    replay = SovereignReplay("Chronos_Vector", bus, symbol="BTCUSDT", timeframe="5m")
    
    async def fast_trigger(event):
        p = event.payload
        current_sim_time = datetime.fromisoformat(p['timestamp'])
        current_price = float(p['close'])
        
        # تسجيل البيانات للرؤية
        reaper.add_kline(p)
        
        # مزامنة السعر والحكم اللحظي
        simulator.current_prices["BTCUSDT"] = current_price
        await council.convene({"BTCUSDT": current_price}, position=None) # Simplified for V4 logic test
        
        # التقاط القرار للتقرير
        member_votes = []
        for v in council.last_votes:
            member_votes.append({
                "judge": v.judge_name, "direction": v.direction, 
                "confidence": v.confidence, "comment": v.comment
            })
        
        reaper.add_judgment({
            "timestamp": p['timestamp'], "price": current_price,
            "judgment": council.last_judgment, "votes": member_votes
        })

    bus.subscribe("market.ohlcv", fast_trigger)
    
    # 4. تشغيل الطيران
    tasks = [asyncio.create_task(bus.start()), asyncio.create_task(simulator.run()), asyncio.create_task(replay.run())]
    for j in judges: tasks.append(asyncio.create_task(j.run()))
    
    start_date = datetime(2026, 1, 24, 0, 0, 0)
    total_samples = 1000
    
    print(f"🚀 Launching Flashback V4 Vector Edition...")
    
    # تعريف مؤشر التقدم
    pbar = tqdm(total=total_samples, desc="🚀 Flashback V4 Vector")
    
    # الاشتراك لتحديث الـ pbar
    bus.subscribe("market.ohlcv", lambda e: pbar.update(1))

    logger.info("DEBUG: Starting Bus and Tasks...")

    print("DEBUG: Starting Warp...")
    await replay.start_warp(speed=TIME_WARP_SPEED, start_date=start_date, max_candles=total_samples)
    print("DEBUG: Warp Finished.")
    
    if 'pbar' in locals():
        pbar.close()
    
    # تصدير التقرير
    report_file = reaper.export(f"docs/REPORTS/flashback_v4_vector_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    print(f"🏁 DONE. Report: {report_file}")

    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(main())
