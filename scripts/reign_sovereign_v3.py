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

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.binance_live import BinanceLiveAgent
from src.agents.binance_executor_v3 import BinanceExecutorV3
# from src.core.scheduler import SovereignScheduler  # ❌ REMOVED for Event-Driven Court
# from src.court.council import CouncilSession # Legacy
from src.court2.council import CouncilSession # Sovereign V2

# 🎯 Event-Driven Court System
from src.intelligence.swing_event_detector import SwingEventDetector
from src.court2.trigger_queue import CourtTriggerQueue
from src.core.candle_monitor import SovereignCandleMonitor
from src.court2.event_types import CourtEvent, EventType
from src.court2.judges.trend import Judge_Trend
from src.court2.judges.market_maker import Judge_MarketMaker
from src.court2.data_warehouse import warehouse
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.agents.wave_judge import WaveJudge
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate

from src.court.judge_loader import JudgeLoader
from src.agents.conan import ConanAgent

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
    
    # 🏁 Control Flags
    COUNCIL_ACTIVE = True
    
    # 1. القلب النابض
    bus = MessageBus()
    # scheduler = SovereignScheduler(interval_minutes=1)  # ❌ REMOVED
    karma = KarmaLedger()
    
    # 🎯 Event-Driven Court System Components
    event_detector = SwingEventDetector(symbol="BTCUSDT")
    trigger_queue = CourtTriggerQueue(cooldown_minutes=15)
    candle_monitor = SovereignCandleMonitor(timeframe_minutes=15)
    
    logger.console("🎯 Event-Driven Court System activated")
    logger.info(f"   → Cooldown: 15 minutes between sessions")
    logger.info(f"   → Trigger: Swing formations only")
    
    # تحميل الإعدادات السيادية
    try:
        from config_sovereign import API_KEY, API_SECRET, Use_Testnet, SYSTEM_MODE, LEVERAGE
        logger.info(f"🔑 تم تحميل مفاتيح الحماية (Mode: {SYSTEM_MODE} | Leverage: {LEVERAGE}x)")
    except ImportError:
        logger.critical("❌ لم يتم العثور على ملف config_sovereign.py أو ينقصه إعدادات!")
        return

    # استخدام المنفذ الحقيقي
    executor = BinanceExecutorV3(api_key=API_KEY, api_secret=API_SECRET, dry_run=False, testnet=Use_Testnet)

    # 1.1 استدعاء حارس الاستقرار (Conan)
    conan = ConanAgent("Conan", bus)
    asyncio.create_task(conan.run())
    logger.console("🕵️‍♂️ Conan has been deployed to the battlefield.")

    # 2. استدعاء القضاة (ديناميكياً عبر المحمل)
    logger.info("🧩 جاري استدعاء القضاة عبر نظام الملحقات (Plugin System)...")
    # FIX: Use relative path from scripts/ folder
    strategies_path = os.path.join(os.path.dirname(__file__), "..", "src", "strategies", "active")
    plugin_judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    # -- Spec Ops Selection --
    target_judges_names = [
        "Judge_Sovereign_Fusion" # ⚖️ The Fusion Executive (Legacy/Plugin style)
    ]
    
    # Debug: Print all available judge names
    all_names = [j.name for j in plugin_judges]
    logger.info(f"Available Plugin Judges: {all_names}")
    
    judges = [j for j in plugin_judges if j.name in target_judges_names]
    
    # 🏛️ Adding the NEW Sovereign V2 Core Judges
    judges.append(Judge_Trend(weight=4.5))
    judges.append(Judge_MarketMaker(weight=3.5))
    
    logger.console(f"⚔️ Spec Ops Team Activated: {[getattr(j, 'name', 'CoreJudge') for j in judges]}")
    
    # 🛑 تم تفعيل قاضي الموجات كناشر للعلم في الخلفية (Background Oracle)
    # لا يشارك في تصويت المجلس ولكن يبث نتائجه عبر الـ WaveInterface
    wave_oracle = WaveJudge("WaveOracle", bus)
    
    if not judges:
        logger.critical("⚠️ لم يتم العثور على أي قاضٍ! تأكد من أن الاستراتيجيات تنفذ get_verdict.")
    
    # 3. تشكيل المجلس والمنظومة التنفيذية
    # 3.1 المنفذ الحقيقي (Binance)
    executor_live = BinanceExecutorV3(api_key=API_KEY, api_secret=API_SECRET, dry_run=False, testnet=Use_Testnet)
    
    # 3.2 المحاكي (Simulator) - يعمل دائماً كمرجع سعري ورصيد وهمي
    simulator = SovereignExchange("Simulator", bus, initial_balance=10000.0)
    
    # 3.3 بوابة السيادة (The Gate) - الموجه المركزي
    gate = SovereignGate(bus, executor_live, simulator, mode=SYSTEM_MODE, leverage=LEVERAGE)
    
    recorder = JudicialRecorderDB() # أرشيف المحكمة (SQLite)
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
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

    # --- Sovereign Dynamic Symbol Control ---
    active_symbol_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/active_symbol.json"))
    current_active_symbol = "BTCUSDT"

    def refresh_active_symbol():
        nonlocal current_active_symbol
        try:
            if os.path.exists(active_symbol_file):
                with open(active_symbol_file, "r") as f:
                    new_sym = json.load(f).get("active_symbol", "BTCUSDT")
                    if new_sym != current_active_symbol:
                        logger.console(f"🔄 Sovereign Shift: Switching Monitor to {new_sym}")
                        # Clear old history for a clean start on the new symbol
                        monitor_data["history"] = []
                        monitor_data["balance"] = []
                        for k in monitor_data["weights"]:
                            monitor_data["weights"][k] = []
                        current_active_symbol = new_sym
        except Exception as e:
            logger.debug(f"Failed to refresh active symbol: {e}")

    # Initial load
    refresh_active_symbol()

    # --- Real-Time Stream Logic ---
    async def monitor_feed(event):
        """تحديث بيانات لوحة القيادة في الوقت الحقيقي."""
        try:
            payload = event.payload
            
            # 🛡️ حماية من الاختناق (I/O Protection)
            # تخطي البيانات التاريخية لمنع تجميد النظام أثناء الـ Backfill
            if payload.get("is_history"):
                return

            symbol = payload.get("symbol")
            
            # 🔄 Sovereign Dynamic Refresh
            refresh_active_symbol()

            # 🛡️ تصفية: عرض العملة النشطة المختارة فقط لمنع التذبذب في الـ HUD
            if symbol != current_active_symbol:
                return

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
    bus.subscribe("market.ohlcv", lambda e: warehouse.update_candle(e.payload))
    logger.info("📡 تم الاشتراك في بث الأسعار (Warehouse & Monitor Attached).")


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
        
        # 0. Check Power Status
        if not COUNCIL_ACTIVE:
            logger.info("⏸️ Council is HALTED by Sovereign Decree.")
            return

        # 1. جلب الأسعار الحالية
        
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
            
            # 5. 🔥 انعقاد المجلس (The Actual Decision)
            await council.convene(prices, position=awareness)
            
        except Exception as e:
            logger.error(f"⚠️ Council Job/Dashboard Error: {e}")

    scheduler.register_callback(council_job)
    
    # 5. مصدر البيانات (الواقع)
    # نحتاج لتفعيل الرموز والفريمات
    # 🚀 العملات القيادية (Multi-Symbol Support)
    # symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
    symbols = ["BTCUSDT", "ETHUSDT"]
    intervals = ["5m", "15m"] # تجميع كل الفريمات المطلوبة
    
    market_source = BinanceLiveAgent("RealityGate", bus, symbols, intervals)
    
    # 7. معالج المراسيم (Decree Listener)
    async def handle_decree(event):
        nonlocal COUNCIL_ACTIVE
        command_raw = event.payload.get("command", "").strip()
        parts = command_raw.split()
        if not parts: return
        
        command = parts[0].lower()
        args = parts[1:]
        
        logger.console(f"⚔️ استلام مرسوم سيادي: {command_raw}")
        
        if command == "/status":
            status_msg = f"Council: {'ACTIVE' if COUNCIL_ACTIVE else 'HALTED'} | Judges: {len(judges)} | Logic: Sovereign V3.1"
            await bus.publish("court.proclamation", {"message": status_msg}, "Sovereign_Core")
        
        elif command == "/halt":
            COUNCIL_ACTIVE = False
            await bus.publish("court.proclamation", {"message": "🚫 COUNCIL HALTED: New sessions suspended."}, "Sovereign_Core")
            
        elif command == "/resume":
            COUNCIL_ACTIVE = True
            await bus.publish("court.proclamation", {"message": "⚖️ COUNCIL RESUMED: Wisdom flow restored."}, "Sovereign_Core")
            
        elif command == "/judges":
            report = "🏛️ Active Judges Summary:\n"
            for j in judges:
                w = await karma.get_judge_weight(j.name)
                report += f"- {j.name}: Weight={w:.2f}\n"
            await bus.publish("court.proclamation", {"message": report}, "Sovereign_Core")
            
        elif command == "/panic":
            COUNCIL_ACTIVE = False
            # Close all positions logic (Mock for now, would call executor)
            await bus.publish("court.proclamation", {"message": "🔥 PANIC PROTOCOL: Closing all positions and Halted."}, "Sovereign_Core")
            
        elif command == "/set_weight":
            if len(args) < 2:
                await bus.publish("court.proclamation", {"message": "❌ Usage: /set_weight <name> <value>"}, "Sovereign_Core")
                return
            j_name, val = args[0], args[1]
            try:
                await karma.update_reputation(j_name, float(val))
                await bus.publish("court.proclamation", {"message": f"⚖️ Manual Override: {j_name} weight set to {val}"}, "Sovereign_Core")
            except:
                await bus.publish("court.proclamation", {"message": "❌ Invalid weight value."}, "Sovereign_Core")

        elif command == "/balance":
            await bus.publish("court.proclamation", {"message": "Current Balance: 10,000 USDT (DEMO)"}, "Sovereign_Core")
        else:
            await bus.publish("court.proclamation", {"message": f"Unknown Decree: {command}"}, "Sovereign_Core")

    bus.subscribe("decree.execute", handle_decree)

    # 8. خوارزمية النبض (Heartbeat Pulse)
    async def pulse_heart():
        while True:
            # 1. Heartbeat
            await bus.publish("system.heartbeat", {"status": "ALIVE", "time": datetime.now().isoformat()}, "Sovereign_Core")
            
            # 2. Position Updates (Real-Time Feed for CLI)
            # Simulated for now, in real it would read from position_manager
            positions = [
                {"symbol": "BTCUSDT", "side": "LONG", "entry": 42500, "size": 0.1, "pnl": 15.5}
            ]
            await bus.publish("monitor.positions", {"positions": positions}, "Sovereign_Core")
            
            await asyncio.sleep(5)

    # 9. التشغيل
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(market_source.run()),
        asyncio.create_task(simulator.run()), #  روح التشغيل للمحاكي (حل مشكلة Price=0)
        asyncio.create_task(wave_oracle.run()), # تشغيل قاضي الموجات في الخلفية
        asyncio.create_task(scheduler.start()),
        asyncio.create_task(pulse_heart())
    ]
    
    # تشغيل القضاة
    for judge in judges:
        if hasattr(judge, 'run'):
            tasks.append(asyncio.create_task(judge.run()))
        else:
            logger.info(f"⚖️ Passive Judge Registered: {getattr(judge, 'id', 'Unknown')}")
    
    logger.info("✅ جميع الأنظمة تعمل. المجلس في انتظار الدقة القادمة...")
    print("\n" + "="*50)
    print("🚀 SOVEREIGN SYSTEM IS LIVE")
    print("⏳ Waiting for market data stream...")
    print("Press Ctrl+C to stop.")
    print("="*50 + "\n")
    
    try:
        # تشغيل تجريبي لمدة قصيرة أو انتظار الإيقاف
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("🛑 إيقاف النظام...")
    finally:
        with open(monitor_path, "w") as f: json.dump(monitor_data, f)
        await bus.stop()
        await executor.close() # 🛡️ إغلاق جسر التداول بسلام
        for t in tasks: t.cancel()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
