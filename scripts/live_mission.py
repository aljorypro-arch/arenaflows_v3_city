"""
مهمة التشغيل الحي (Live Mission)
تستخدم BinanceLiveAgent للتداول في الوقت الفعلي.
"""
import asyncio
import logging
import sys
import os

# إضافة المسار الجذري للمشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
import sys
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.court.judge_loader import JudgeLoader
from src.agents.conan import ConanAgent
from src.intelligence.weight_coordinator import WeightCoordinator
from src.intelligence.anomaly_detector import AnomalyDetector
from src.simulator.exchange import SovereignExchange
from src.agents.wave_judge import WaveJudge
from src.court.kernel import CourtKernel
from src.court.judicial_vault import JudicialVault
from src.court.meta_judge import MetaJudge
from src.court.governor import SovereignGovernor
from src.intelligence.trust_engine import TrustEngine
from src.agents.judicial_recorder import JudicialRecorder
from src.agents.binance_live import BinanceLiveAgent

# إعداد نظام السجلات السيادي
log_format = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
logging.basicConfig(
    level=logging.INFO,
    format=log_format,
    handlers=[
        logging.FileHandler("logs/live_mission.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("LiveMission")

import argparse

async def run_live_mission(args):
    """تشغيل مهمة التداول الحي بأحدث المعايير السيادية"""
    
    logger.info("🔴" * 30)
    logger.info("🚀 تشغيل النظام في الوضع الحي (SOVEREIGN LIVE MODE)")
    logger.info("🔴" * 30)
    
    # تحويل سلسلة الرموز النصية إلى قائمة
    target_symbols = [s.strip().upper() for s in args.symbols.split(",")]
    logger.info(f"🎯 الأهداف المحددة: {target_symbols}")

    # 1. إنشاء ناقل الرسائل (الإصدار المتعدد)
    bus = MessageBus()
    
    # 2. إعداد المسارات
    log_dir = "data/court_live"
    
    from src.agents.canvas_bridge import CanvasBridgeAgent
    from src.core.web_server import start_server_async
    
    # 3. إيقاظ الجيش السيادي (Council of Wisdom)
    logger.info("\n⚔️ تجهيز الجيش السيادي + تشغيل المصنع (The Forge)...")
    
    # محرك الويب والمصنع (Web Server & Forge Master)
    asyncio.create_task(start_server_async())
    
    exchange = SovereignExchange("SovereignEx", bus, initial_balance=3000.0)
    
    # المكونات الأساسية للنظام
    wave = WaveJudge("WaveJudge", bus)
    court = CourtKernel("SovereignCourt", bus)
    vault_judicial = JudicialVault("JudicialVault", bus)
    meta_judge = MetaJudge("TheMetaJudge", bus, vault=vault_judicial)
    governor = SovereignGovernor("SovereignGovernor", bus)
    trust = TrustEngine("TrustEngine", bus)
    recorder = JudicialRecorder("ArchivistLive", bus, log_dir)
    bridge = CanvasBridgeAgent("CanvasBridge", bus)

    # تحميل القضاة ديناميكياً (الاستراتيجيات المعتمدة في الوضع الجديد)
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../src/strategies/active"))
    dynamic_judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    
    # القضاة المعتمدون في المعمارية المحدثة
    target_judge_names = []
    selected_judges = [j for j in dynamic_judges if j.name in target_judge_names]
    
    if not selected_judges:
        logger.warning("⚠️ لم يتم العثور على القضاة المستهدفين في /active، جاري البحث في المجلد الرئيسي...")
        strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../src/strategies"))
        dynamic_judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
        selected_judges = [j for j in dynamic_judges if j.name in target_judge_names]

    logger.info(f"✨ تم تجنيد {len(selected_judges)} قضاة استراتيجيين للمجلس.")
    
    # وكلاء المراقبة والتحليل
    conan = ConanAgent("Conan", bus)
    coordinator = WeightCoordinator("WeightCoordinator", bus)
    anomaly = AnomalyDetector("AnomalyDetector", bus)
    
    # ** تجميع الفريمات المطلوبة من الجيش السيادي **
    if args.intervals:
        target_intervals = [i.strip() for i in args.intervals.split(",")]
    else:
        collected_intervals = set()
        for strat in selected_judges:
            reqs = getattr(strat, "required_timeframes", ["1m"])
            for r in reqs: collected_intervals.add(r)
        target_intervals = list(collected_intervals) if collected_intervals else ["1m"]
    
    live_agent = BinanceLiveAgent(
        name="RealityGate",
        bus=bus,
        symbols=target_symbols,
        intervals=target_intervals
    )
    
    agents = [
        exchange, wave, court, meta_judge, governor,
        vault_judicial, trust, recorder, 
        live_agent, bridge, conan,
        coordinator, anomaly
    ] + selected_judges
    
    # 4. تشغيل ناقل الرسائل أولاً (القلب النابض)
    bus_task = asyncio.create_task(bus.start())
    # انتظار قصير لضمان جاهزية القنوات
    await asyncio.sleep(1)

    # 5. تشغيل كافة الوكلاء
    logger.info("🚀 تشغيل الوكلاء...")
    agent_tasks = []
    for agent in agents:
        agent_tasks.append(asyncio.create_task(agent.run()))
    
    # انتظار قصير لاستقرار الوكلاء
    await asyncio.sleep(2)
    
    logger.info("\n" + "📡" * 30)
    logger.info(f"⏳ النظام متصل بالواقع الآن.")
    logger.info(f"🏛️  لوحة التحكم (Canvas): http://localhost:8000")
    logger.info(f"⚒️  المصنع السيادي (Forge): http://localhost:8000/forge.html")
    logger.info(f"   - الرموز: {target_symbols}")
    logger.info(f"   - الفريمات: {target_intervals}")
    logger.info("📡" * 30)
    
    try:
        # تشغيل لانهائي (حتى يقرر المستخدم الإيقاف بـ Ctrl+C)
        # نستخدم asyncio.Event للانتظار
        stop_event = asyncio.Event()
        await stop_event.wait()
        
    except asyncio.CancelledError:
        logger.info("🛑 تم طلب إيقاف النظام.")
    except KeyboardInterrupt:
        logger.info("🛑 تم إيقاف النظام يدوياً.")
    finally:
        # تنظيف وإغلاق
        logger.info("\n⬇️ جاري إغلاق النظام...")
        await bus.stop()
        
        for task in agent_tasks:
            task.cancel()
        
        await asyncio.gather(*agent_tasks, return_exceptions=True)
        
        recorder.finalize()
        logger.info("👋 تم إغلاق النظام الحي بالكامل.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live Mission: Sovereign Real-Time Trading System")
    
    parser.add_argument("--symbols", type=str, default="BTCUSDT,ETHUSDT", 
                        help="Comma-separated list of symbols to trade (e.g. 'BTCUSDT,ETHUSDT')")
    parser.add_argument("--intervals", type=str, default=None, 
                        help="Comma-separated timeframes (e.g. '1m,5m'). If None, auto-detects from strategies.")
    
    args = parser.parse_args()
    
    try:
        asyncio.run(run_live_mission(args))
    except KeyboardInterrupt:
        pass
