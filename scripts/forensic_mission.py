"""
مهمة التحقيق الجنائي السيادية (Forensic Mission)
نسخة محدثة تستخدم النظام السيادي الجديد:
- DataVault لإدارة البيانات
- SovereignReplay V2 لإعادة البث
- فترة محاكاة: أسبوع واحد (7 أيام)
"""
import sys
import os

# إضافة المسار الجذري للمشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import asyncio
import logging
from datetime import datetime, timedelta
from src.core.bus import MessageBus
import sys
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.data.data_vault import DataVault
from src.agents.replay_agent_v2 import SovereignReplay
from src.agents.chronos import ChronosGate
from src.agents.oracle_agent import OracleAgent
from src.agents.wave_judge import WaveJudge
from src.court.kernel import CourtKernel
from src.court.meta_judge import MetaJudge
from src.court.governor import SovereignGovernor
from src.court.judicial_vault import JudicialVault
from src.intelligence.trust_engine import TrustEngine
from src.simulator.exchange import SovereignExchange
from src.agents.judicial_recorder import JudicialRecorder
from src.agents.strategy_whalehunterv2 import Strategy_WhaleHunterV2
from src.agents.strategy_thesontrustv2 import Strategy_TheSonTrustV2
from src.agents.strategy_sovereignlight import Strategy_SovereignLight
from src.agents.strategy_goldenbeast import Strategy_GoldenBeast

# إعداد نظام السجلات السيادي
log_format = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
logging.basicConfig(
    level=logging.INFO,
    format=log_format,
    handlers=[
        logging.FileHandler("logs/forensic_mission.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("ForensicMission")


import argparse

async def run_forensic_mission(args):
    """تشغيل مهمة التحقيق الجنائي السيادية"""
    
    logger.info("🛡️" * 30)
    logger.info("🚀 مهمة التحقيق الجنائي السيادية - النسخة المحدثة")
    logger.info("🛡️" * 30)
    
    # 1. إنشاء ناقل الرسائل
    bus = MessageBus()
    
    # 2. إنشاء خزينة البيانات السيادية
    logger.info("📦 تهيئة خزينة البيانات السيادية...")
    vault = DataVault()
    
    # التحقق من توفر البيانات
    symbols = vault.get_available_symbols()
    target_symbol = args.symbol
    if target_symbol not in symbols:
        logger.error(f"❌ بيانات {target_symbol} غير متوفرة!")
        logger.info("الرموز المتوفرة: " + ", ".join(symbols))
        logger.info("قم بتشغيل: python scripts/download_historical_data.py")
        return
    
    # عرض معلومات البيانات
    info = vault.get_data_info(target_symbol)
    logger.info(f"📊 معلومات البيانات:")
    logger.info(f"   - الرمز: {info['symbol']}")
    logger.info(f"   - عدد الشموع: {info['total_candles']}")
    logger.info(f"   - الفترة: {info['start_date']} إلى {info['end_date']}")
    logger.info(f"   - المدة: {info['duration_days']} أيام")
    
    # 3. حساب فترة المحاكاة بناءً على المدخلات
    end_date = info['end_date']
    # إذا تم تحديد أيام، نأخذ آخر N أيام
    start_date = end_date - timedelta(days=args.days)
    
    # التحقق من أن تاريخ البداية صالح
    if start_date < info['start_date']:
        start_date = info['start_date']
        logger.warning("⚠️ المدة المطلوبة أكبر من البيانات المتوفرة، سيتم استخدام كامل البيانات.")

    logger.info(f"\n⏰ فترة المحاكاة:")
    logger.info(f"   - البداية: {start_date}")
    logger.info(f"   - النهاية: {end_date}")
    logger.info(f"   - المدة: {args.days} أيام")
    logger.info(f"   - السرعة: {args.speed}x")
    
    # 4. إعداد المسارات السيادية
    log_dir = "data/court"
    
    from src.agents.canvas_bridge import CanvasBridgeAgent
    from src.core.web_server import start_server_async
    
    # 5. إيقاظ الجيش السيادي
    logger.info("\n⚔️ تجهيز الجيش السيادي...")
    
    # محرك الويب (كمهمة متزامنة داخل نفس الحلقة)
    asyncio.create_task(start_server_async())
    
    exchange = SovereignExchange("SovereignEx", bus, initial_balance=3000.0)
    chronos = ChronosGate("Chronos", bus)
    oracle = OracleAgent("Oracle", bus)
    wave = WaveJudge("WaveJudge", bus)
    court = CourtKernel("SovereignCourt", bus)
    vault_judicial = JudicialVault("JudicialVault", bus)
    meta_judge = MetaJudge("TheMetaJudge", bus, vault=vault_judicial)
    governor = SovereignGovernor("SovereignGovernor", bus)
    trust = TrustEngine("TrustEngine", bus)
    recorder = JudicialRecorder("Archivist", bus, log_dir)
    bridge = CanvasBridgeAgent("CanvasBridge", bus)
    
    # استنفار نخب الاستراتيجيات السيادية
    whale = Strategy_WhaleHunterV2("WhaleHunter", bus)
    sontrust = Strategy_TheSonTrustV2("SonTrust", bus)
    light = Strategy_SovereignLight("SovereignLight", bus)
    beast = Strategy_GoldenBeast("GoldenBeast", bus)
    
    # إنشاء وكيل إعادة البث السيادي (V2)
    replay = SovereignReplay(
        name="ReplayEngine",
        bus=bus,
        symbol=target_symbol,
        timeframe="1m",
        data_vault=vault
    )
    
    agents = [exchange, chronos, oracle, wave, court, meta_judge, governor, vault_judicial, trust, whale, sontrust, light, beast, recorder, replay, bridge]
    
    # تشغيل كافة الوكلاء في فضاء المهام
    logger.info("🚀 تشغيل الوكلاء...")
    agent_tasks = []
    for agent in agents:
        agent_tasks.append(asyncio.create_task(agent.run()))
    
    # انتظار قصير لضمان اكتمال الـ setup
    await asyncio.sleep(2)
    
    # تشغيل ناقل الرسائل
    bus_task = asyncio.create_task(bus.start())
    
    logger.info("\n" + "🛡️" * 30)
    logger.info("⏳ بدء طي الزمان السيادي... تصفح الساحة في: http://localhost:8000")
    logger.info("🛡️" * 30)
    
    # 6. طي الزمان (بسرعة توربو)
    try:
        await replay.start_warp(
            speed=args.speed,       # سرعة متغيرة من المدخلات
            start_date=start_date,
            end_date=end_date
        )
    except Exception as e:
        logger.error(f"❌ خطأ أثناء طي الزمان: {e}")
        import traceback
        logger.error(traceback.format_exc())
    
    # 7. مهلة انتظار لضمان معالجة كافة الأحداث
    logger.info("\n⏳ انتهاء طي الزمان. بانتظار تصفية طابور الرسائل...")
    while not bus._queue.empty():
        await asyncio.sleep(1)
    await asyncio.sleep(2)  # مهلة أمان أخيرة
    
    # 8. الختام وتوثيق النصر
    recorder.finalize()
    
    logger.info("\n" + "⚖️" * 30)
    logger.info("📊 تقرير الانتصارات القضائية")
    logger.info("⚖️" * 30)
    
    report = exchange.generate_detailed_report()
    for k, v in report.items():
        logger.info(f"{k}: {v}")
    
    logger.info("⚖️" * 30)
    logger.info("✅ اكتملت المهمة الجنائية السيادية بنجاح!")
    logger.info("⚖️" * 30)
    
    await bus.stop()
    await bus_task
    
    # 9. إغلاق العملاء (Cleanup)
    logger.info("🧹 تنظيف وإغلاق المهام...")
    for task in agent_tasks:
        task.cancel()
    
    # انتظار إلغاء المهام
    await asyncio.gather(*agent_tasks, return_exceptions=True)
    logger.info("👋 تم إغلاق النظام بالكامل.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Forensic Mission: Sovereign Historical Replay")
    
    parser.add_argument("--days", type=int, default=7, help="Number of days to simulate (default: 7)")
    parser.add_argument("--speed", type=int, default=200, help="Replay speed (candles/sec) (default: 200)")
    parser.add_argument("--symbol", type=str, default="BTCUSDT", help="Trading symbol (default: BTCUSDT)")
    
    args = parser.parse_args()
    
    try:
        asyncio.run(run_forensic_mission(args))
    except KeyboardInterrupt:
        pass
