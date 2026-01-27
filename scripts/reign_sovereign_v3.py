"""
👑 حكم السيادة - الإصدار الثالث (Reign of Sovereign V3)
مجلس الحكمة (The Council of Wisdom)
"""
import asyncio
import logging
import sys
import os
from datetime import datetime

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
from src.agents.binance_live import BinanceLiveAgent
from src.agents.binance_executor_v3 import BinanceExecutorV3
from src.core.scheduler import SovereignScheduler
from src.court.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.agents.wave_judge import WaveJudge

from src.court.judge_loader import JudgeLoader

# ==============================================================================
# 🏛️ PROCLAMATION LOGGING SYSTEM (The Royal Herald)
# ==============================================================================
PROCLAMATION_LEVEL = 25  # Between INFO(20) and WARNING(30)
logging.addLevelName(PROCLAMATION_LEVEL, "PROCLAMATION")

def _console(self, message, *args, **kwargs):
    """طباعة رسالة من مستوى PROCLAMATION (تظهر في الشاشة والملف)."""
    if self.isEnabledFor(PROCLAMATION_LEVEL):
        self._log(PROCLAMATION_LEVEL, message, args, **kwargs)

logging.Logger.console = _console  # حقن الدالة في كل Logger

# إعداد السجلات المتقدم (Dual Handler System)
log_format = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"

# 1. File Handler: يحفظ كل شيء (INFO+)
file_handler = logging.FileHandler("logs/reign_v3.log", encoding="utf-8")
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter(log_format))

# 2. Console Handler: يطبع فقط PROCLAMATION+ (الإعلانات الهامة والأخطاء)
console_handler = logging.StreamHandler()
console_handler.setLevel(PROCLAMATION_LEVEL)  # 25+
console_handler.setFormatter(logging.Formatter(log_format))

# تطبيق الإعدادات على الـ Root Logger
logging.basicConfig(level=logging.INFO, handlers=[file_handler, console_handler])

logger = logging.getLogger("ReignV3")

class MockExecutor:
    """منفذ وهمي للاختبار الآمن."""
    async def execute_mandate(self, mandate: dict):
        logger.info(f"🧪 [DRY RUN] Would Execute: {mandate}")

async def main():
    logger.console("👑 Sovereign V3 Starting... (Council of Wisdom)")
    
    # 1. القلب النابض
    bus = MessageBus()
    scheduler = SovereignScheduler(interval_minutes=5) # كل 5 دقائق
    karma = KarmaLedger()
    
    # تحميل الإعدادات السيادية
    try:
        from config_sovereign import API_KEY, API_SECRET, Use_Testnet
        logger.info(f"🔑 تم تحميل مفاتيح الحماية (Testnet: {Use_Testnet})")
    except ImportError:
        logger.critical("❌ لم يتم العثور على ملف config_sovereign.py! يرجى إنشاؤه.")
        return

    # استخدام المنفذ الحقيقي
    executor = BinanceExecutorV3(api_key=API_KEY, api_secret=API_SECRET, dry_run=False, testnet=Use_Testnet)

    # 2. استدعاء القضاة (ديناميكياً عبر المحمل)
    logger.info("🧩 جاري استدعاء القضاة عبر نظام الملحقات (Plugin System)...")
    # FIX: Use relative path from scripts/ folder
    strategies_path = os.path.join(os.path.dirname(__file__), "..", "src", "strategies")
    judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    # -- Spec Ops Selection --
    target_judges = [
        "Judge_Sovereign_Math" # 📐 The Mathematician (Full Authority Mode)
    ]
    
    # Debug: Print all available judge names
    all_names = [j.name for j in judges]
    logger.info(f"Available Judges: {all_names}")
    
    judges = [j for j in judges if j.name in target_judges]
    logger.console(f"⚔️ Spec Ops Team Activated: {[j.name for j in judges]}")
    
    # 🛑 تم توحيد النظام: WaveJudge أصبح قاضياً عادياً يُحمل عبر JudgeLoader
    # wave_service = WaveJudge("WaveJudge", bus) # DEPRECATED in V3.1 Unified
    
    if not judges:
        logger.critical("⚠️ لم يتم العثور على أي قاضٍ! تأكد من أن الاستراتيجيات تنفذ get_verdict.")
    
    # 3. تشكيل المجلس
    recorder = JudicialRecorderDB() # أرشيف المحكمة (SQLite)
    council = CouncilSession(judges, executor, karma, recorder)
    
    # 4. مدير المراكز الافتراضية (Position Manager)
    from src.court.position_manager import PositionManager
    position_manager = PositionManager(karma)
    
    # 6. Monitor Bridge (لوحة القيادة)
    monitor_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../src/lab/monitor.json"))
    
    # تهيئة بيانات المراقبة عالمياً
    monitor_data = {
        "history": [],
        "trades": [],
        "weights": {j.name: [] for j in judges},
        "balance": []
    }
    
    # تصفية الملف عند البدء
    import json
    with open(monitor_path, "w") as f:
        json.dump(monitor_data, f)
        
    logger.info(f"📺 تم ضبط تردد البث إلى لوحة القيادة: {monitor_path}")

    # --- Real-Time Stream Logic ---
    async def monitor_feed(event):
        """تحديث لوحة القيادة لحظياً مع كل شمعة."""
        try:
            payload = event.payload
            
            # 1. Filter: Visualize ONLY the 5m timeframe for consistency
            if payload.get("timeframe") != "5m":
                return

            # 2. Use Candle Start Time as the Key
            # payload['timestamp'] comes as ISO string from BinanceAgent (candle start time)
            raw_ts = payload.get("timestamp")
            # Convert to display friendly format (consistent with history)
            # Assumption: raw_ts is ISO format.
            dt_obj = datetime.fromisoformat(raw_ts)
            display_time = dt_obj.strftime("%Y-%m-%d %H:%M")

            candle_entry = {
                "time": display_time,
                "open": payload.get("open"),
                "high": payload.get("high"),
                "low": payload.get("low"),
                "close": payload.get("close"),
                "volume": payload.get("volume"),
                "price": payload.get("close")
            }
            
            # 3. Update-or-Append Logic
            if monitor_data["history"]:
                last_candle = monitor_data["history"][-1]
                if last_candle["time"] == display_time:
                    # Update *in place* to animate the current candle
                    monitor_data["history"][-1] = candle_entry
                else:
                    # New candle started
                    monitor_data["history"].append(candle_entry)
            else:
                monitor_data["history"].append(candle_entry)
            
            # تقليص الذاكرة
            if len(monitor_data["history"]) > 200:
                monitor_data["history"] = monitor_data["history"][-200:]
                monitor_data["balance"] = monitor_data["balance"][-200:]
                for k in monitor_data["weights"]:
                     monitor_data["weights"][k] = monitor_data["weights"][k][-200:]

            # Balance (Mock or Real)
            balance = 3000 
            # Only append balance if it's a new time step to avoid array mismatch? 
            # Actually dashboard handles length mismatch usually, but let's keep it synced.
            # Ideally balance tracks history length.
            # Simplified: always append to match history len (bad) or map by time.
            # For simplicity: Just ensure we have a balance entry for this time
            # We will just overwrite/append analogous to history
            
            current_bal_entry = {"time": display_time, "usdt": balance}
            if monitor_data["balance"]:
                if monitor_data["balance"][-1]["time"] == display_time:
                     monitor_data["balance"][-1] = current_bal_entry
                else:
                     monitor_data["balance"].append(current_bal_entry)
            else:
                monitor_data["balance"].append(current_bal_entry)

            # Weights Update
            for j in judges:
                # We need to fetch weight. Ideally, we cache it.
                # Since this runs every msg, hitting DB is heavy. 
                # Optimization: Only fetch if it's a NEW candle or every X seconds.
                # For now, we reuse the last known weight if we are just updating the candle.
                
                # Fetch fresh weight rarely (or if list is empty)
                current_w = 1.0 # default
                if monitor_data["weights"][j.name]:
                    current_w = monitor_data["weights"][j.name][-1]
                
                # If we are updating the current candle, we update the weight entry too (overwrite)
                # If we are appending a new candle, we append the weight
                
                # Actually, weight changes only on COUNCIL SESSION (every 5m). 
                # So mostly it's static.
                
                if monitor_data["weights"][j.name] and len(monitor_data["weights"][j.name]) == len(monitor_data["history"]):
                     # Correct length, update last
                     monitor_data["weights"][j.name][-1] = current_w
                elif monitor_data["weights"][j.name] and len(monitor_data["weights"][j.name]) > len(monitor_data["history"]):
                     # Weird case
                     pass 
                else:
                     # Shorter, so append (or fetch fresh if we want precise sync)
                     monitor_data["weights"][j.name].append(current_w)

            # الكتابة للملف
            with open(monitor_path, "w") as f:
                json.dump(monitor_data, f)
                
        except Exception as e:
            pass # Ignore write collisions

    # الاشتراك في قناة السوق
    bus.subscribe("market.ohlcv", monitor_feed)
    logger.info("📡 تم الاشتراك في بث الأسعار (Real-Time Monitor Attached).")


    # 4. تسجيل المجلس في الجدول الزمني
    # نستخدم دالة التفافية (Wrapper) لجلب الأسعار وتشغيل المدقق
    async def council_job():
        # 1. جلب الأسعار الحالية
        prices = market_source.get_current_prices()
        current_price = prices.get("BTCUSDT", 0)
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        # 2. تشغيل المحقق الآلي (لمراجعة القرارات القديمة)
        await karma.audit_pending_votes(prices)
        
        # 3. الوعي المزدوج (Dual Awareness: Binance + Virtual)
        binance_pos = await executor.get_position("BTCUSDT")
        virtual_pos = position_manager.get_virtual_position("BTCUSDT", current_price)
        
        # الأولوية: بينانس الحقيقي ثم الافتراضي
        if binance_pos and binance_pos.get('side'):
            awareness = binance_pos
        elif virtual_pos:
            awareness = virtual_pos
        else:
            awareness = None
        
        # 4. عقد المجلس (للقرارات الجديدة)
        await council.convene(prices, position=awareness)
        
        # 4. 🎥 تحديث لوحة القيادة (The Theater)
        try:
            # History
            monitor_data["history"].append({"time": current_time, "price": current_price})
            
            # Balance (Mock or Real)
            balance = 3000 # Dummy for now, or fetch from executor if available
            monitor_data["balance"].append({"time": current_time, "usdt": balance})
            
            # Weights
            for j in judges:
                w = await karma.get_judge_weight(j.name)
                monitor_data["weights"][j.name].append(w)
            
            # Trades (From Karma or Recorder - Simplified for now)
            # monitor_data["trades"] = ... 
            
            with open(monitor_path, "w") as f:
                json.dump(monitor_data, f)
                
            logger.info(f"📡 Update Sent to Dashboard @ {current_time} | Price: {current_price}")
            
        except Exception as e:
            logger.error(f"⚠️ Dashboard Update Failed: {e}")

    scheduler.register_callback(council_job)
    
    # 5. مصدر البيانات (الواقع)
    # نحتاج لتفعيل الرموز والفريمات
    symbols = ["BTCUSDT"]
    intervals = ["5m", "15m", "1h"] # تجميع كل الفريمات المطلوبة
    
    market_source = BinanceLiveAgent("RealityGate", bus, symbols, intervals)
    
    # 6. التشغيل
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(market_source.run()),
        asyncio.create_task(scheduler.start())
        # asyncio.create_task(wave_service.run()) # Removed in V3.1
    ]
    
    # تشغيل القضاة
    for judge in judges:
        tasks.append(asyncio.create_task(judge.run()))
    
    logger.info("✅ جميع الأنظمة تعمل. المجلس في انتظار الدقة القادمة...")
    
    try:
        # تشغيل تجريبي لمدة قصيرة أو انتظار الإيقاف
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("🛑 إيقاف النظام...")
    finally:
        with open(monitor_path, "w") as f: json.dump(monitor_data, f)
        await bus.stop()
        for t in tasks: t.cancel()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
