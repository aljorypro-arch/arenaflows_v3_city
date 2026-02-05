
import asyncio
import logging
import sys
import os
import argparse
from datetime import datetime
import pandas as pd
from tqdm import tqdm

# إضافة المسار الجذري للمشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.bus import MessageBus
from src.court.karma_ledger import KarmaLedger
from src.court.judge_loader import JudgeLoader
from src.court.council import CouncilSession
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judicial_db import JudicialRecorderDB
from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector

# VisualReaper is usually local in scripts or lib
# We will use the one from reign_flashback_v3 as per v4 script
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))
from scripts.reign_flashback_v3 import VisualReaper

# إعدادات اللوجر
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("SovereignChallenge")

async def run_challenge_round(round_name, start_date_str, end_date_str, report_dir):
    """
    تنفيذ جولة واحدة من التحدي السيادي
    """
    print(f"\n" + "⚔️" * 30)
    print(f"🚀 STARTING {round_name}")
    print(f"📅 Period: {start_date_str} -> {end_date_str}")
    print("⚔️" * 30 + "\n")

    # 1. إعداد المسارات
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        
    # 2. تهيئة المكونات (نسخة طبق الأصل من V4)
    bus = MessageBus()
    karma = KarmaLedger()
    
    # المحاكي والبوابات
    simulator = SovereignExchange("Simulator", bus, initial_balance=10000.0)
    await simulator.reset(initial_usdt=10000.0)
    gate = SovereignGate(bus, executor_live=None, executor_sim=simulator, mode="DEMO", leverage=5.0)
    
    # 🏛️ قاعدة بيانات خاصة للمجلس (COUNCIL PRIVATE DB)
    council_db_path = os.path.join(os.path.dirname(__file__), "../../data/court_live/council_court.db")
    recorder = JudicialRecorderDB(db_path=os.path.abspath(council_db_path)) 
    
    # محرك الريبلاي
    # Note: SovereignReplay_Vector instantiates with mostly same args? 
    # Check if SovereignReplay_Vector needs specific args.
    # reign_flashback_v4: SovereignReplay("Chronos_Vector", bus, symbol="BTCUSDT", timeframe="5m")
    replay = SovereignReplay_Vector("ReplayEngine", bus, symbol="BTCUSDT", timeframe="15m")
    
    # 3. تحميل القاضي (Sovereign Sweep)
    strategies_path = "src/strategies"
    judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    # تصفية قضاة المجلس السيادي (The Council of Four)
    # target_judges = [
    #     "Judge_Sovereign_Elliott",
    #     "Judge_Sovereign_Chop",
    #     "Judge_Sovereign_Trend",
    #     "Judge_Sovereign_Professor"
    # ]
    target_judges = [
        "Judge_Sovereign_Elliott",
    ]

    judges = [j for j in judges if j.name in target_judges]
    
    if not judges:
        print(f"❌ ERROR: No target judges found! Needed: {target_judges}")
        return
    else:
        print(f"🏛️  Council Assembled: {[j.name for j in judges]}")

    # ترقية القاضي لمحرك Vector
    for j in judges:
        if hasattr(j, 'engine'):
            j.engine = SwingMACD_Vector()
            print(f"⚡ Judge {j.name} upgraded to VECTOR ENGINE.")

    # 4. تفعيل المجلس
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 5. معالج الأحداث السريع (Fast Trigger)
    async def fast_trigger(event):
        p = event.payload
        try:
            # استخراج السعر والوقت
            # Payload format from Replay Vector usually has 'close', 'timestamp' (iso string)
            current_price = float(p.get('close', 0))
            
            # تحديث المحاكي
            simulator.current_prices["BTCUSDT"] = current_price
            
            # استدعاء المجلس
            # convene expects: prices_dict, position=None
            await council.convene({"BTCUSDT": current_price}, position=None)
            
            # تحديث شريط التقدم
            pbar.update(1)
            
        except Exception as e:
            logger.error(f"Event Error: {e}")

    # الاشتراك في السوق
    bus.subscribe("market.ohlcv", fast_trigger)

    # 6. تشغيل المهام (بدون council.run)
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(simulator.run()),
        asyncio.create_task(replay.run())
    ]
    for j in judges: tasks.append(asyncio.create_task(j.run()))

    # 7. إعداد شريط التقدم Visual Progress
    start_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date_str, "%Y-%m-%d")
    
    # تقدير عدد الشموع
    total_days = (end_dt - start_dt).days
    estimated_candles = total_days * 96 
    
    pbar = tqdm(total=estimated_candles, desc=f"🛡️ {round_name}", unit="candle")
    
    # 7. بدء المحاكاة (Direct Injection)
    # ملاحظة: تم تصحيح الاستدعاء بناءً على توقيع SovereignReplay_Vector
    try:
        await replay.start_warp(
            speed=5000, 
            start_date=start_dt, 
            max_candles=estimated_candles + 100 # Add buffer
        )
    except Exception as e:
        logger.error(f"❌ Replay Error: {e}")
    finally:
        pbar.close()

    # 8. توليد التقرير
    reaper = VisualReaper(symbol="BTCUSDT")
    # نحتاج لحقن بيانات المحاكاة في Reaper يدوياً أو عبر الذاكرة المشتركة
    # لكن Reaper يعتمد عادة على تجميع الـ Trades من الذاكرة
    # هنا سنقوم بإنشاء تقرير نصي مخصص للنتائج
    
    final_equity = simulator.get_total_equity()
    # للحصول على الدقة نطلب من Simulator تقريره
    
    report_file = os.path.join(report_dir, f"Report_{round_name.replace(' ', '_')}.txt")
    
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(f"# 🛡️ SOVEREIGN CHALLENGE REPORT: {round_name}\n")
        f.write(f"# JUDGE: The Council (Elliott, Chop, Trend, Professor)\n")
        f.write(f"# DATA: {start_date_str} -> {end_date_str} (15m)\n")
        f.write("-" * 50 + "\n")
        f.write(f"Final Balance: ${simulator.get_total_equity():.2f}\n")
        f.write(f"Equity (USDT): {simulator.balances.get('USDT', 0):.2f}\n")
        # سيتم إضافة المزيد من التفاصيل لاحقاً عند دمج Reaper بشكل كامل
        
    print(f"\n✅ Round Completed. Report: {report_file}")

    # تنظيف
    for t in tasks: t.cancel()
    await bus.stop()

async def main():
    parser = argparse.ArgumentParser(description="Sovereign Challenge Arena")
    parser.add_argument("--round", type=str, required=True, help="Round Name (e.g. CRASH, CHOP, TREND)")
    parser.add_argument("--start", type=str, required=True, help="Start Date YYYY-MM-DD")
    parser.add_argument("--end", type=str, required=True, help="End Date YYYY-MM-DD")
    
    args = parser.parse_args()
    
    base_report_dir = f"docs/REPORTS/CHALLENGE/{args.round}"
    
    await run_challenge_round(args.round, args.start, args.end, base_report_dir)

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
