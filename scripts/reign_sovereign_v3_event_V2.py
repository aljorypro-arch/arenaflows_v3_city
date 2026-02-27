"""
👑 حكم السيادة - الإصدار الثالث (Reign of Sovereign V3)
🎯 Event-Driven Court System Edition
مجلس الحكمة (The Council of Wisdom) - Triggered by Market Structure

الفرق الأساسي عن V3 القديم:
- ❌ لا يوجد Scheduler (كل دقيقة)
- ✅ Event-Driven: المحكمة تنعقد فقط عند تشكل Swings
- ✅ Time-Gated: Cooldown Period 15m بين الجلسات
- ✅ Trigger Reason: كل جلسة مسجّلة بسببها (Event Metadata)
"""
import asyncio
import logging
import sys
import os
import argparse
from datetime import datetime

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

if sys.platform == 'win32':
    # استخدام ProactorEventLoop لدعم subprocess على Windows
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.binance_live import BinanceLiveAgent
from src.agents.binance_executor_v3 import BinanceExecutorV3

# 🎯 Event-Driven Court System
from src.intelligence.swing_event_detector import SwingEventDetector
from src.court2.trigger_queue import CourtTriggerQueue
from src.court2.data_warehouse import DataWarehouse # This line was added based on the instruction's snippet
from src.court2.decree_handler import DecreeManager  # ✅ نظام المراسيم الموديلر
from src.core.candle_monitor import SovereignCandleMonitor # Corrected from 'reignCandleMonitor'
from src.court2.event_types import CourtEvent, EventType

from src.court2.council import CouncilSession
from src.court2.data_warehouse import warehouse
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.agents.wave_judge import WaveJudge
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.intelligence.reinforcement.reinforcement_layer import ReinforcementLayer
from src.intelligence.genetic_memory import sequencer  # 🧬 الذكرة الجينية السيادية

# 👑 نفس القاضي الفائز في جلسات الفلاش باك
from src.strategies.active.Judge_Sovereign_V4_Supreme import Strategy_Judge_Sovereign_V4_Supreme

from src.agents.conan import ConanAgent

# 🏆 Golden Trigger Engines (مشتقة من تحليل T0005/T0007 — بدون WaveOracle)
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.libraries.indicators.macd_signals import MACDSignalsEngine, MACDSignalType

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
file_handler = logging.FileHandler("logs/reign_v3_event.log", encoding="utf-8")
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter(log_format))

# 2. Console Handler: يطبع فقط PROCLAMATION+ (الإعلانات الهامة والأخطاء)
console_handler = logging.StreamHandler()
console_handler.setLevel(PROCLAMATION_LEVEL)  # 25+
console_handler.setFormatter(logging.Formatter(log_format))

# تطبيق الإعدادات على الـ Root Logger
logging.basicConfig(level=logging.INFO, handlers=[file_handler, console_handler])

logger = logging.getLogger("ReignV3.Event")

class MockExecutor:
    """منفذ وهمي للاختبار الآمن."""
    async def execute_mandate(self, mandate: dict):
        logger.info(f"🧪 [DRY RUN] Would Execute: {mandate}")

async def main():
    logger.console("👑 Sovereign V3 Starting... (Event-Driven Edition)")
    
    # 🧬 تسجيل لحظة الولادة (Birth)
    sequencer.sequence("BIRTH", {"v": "3.0", "mode": "Event-Driven", "time": datetime.now().isoformat()})
    
    # 🏁 Control Flags
    parser = argparse.ArgumentParser()
    parser.add_argument("--chart", action="store_true", help="Enable Live CLI Chart")
    cli_args, _ = parser.parse_known_args()
    
    ENABLE_CHART = cli_args.chart
    COUNCIL_ACTIVE = True
    
    # 1. القلب النابض
    bus = MessageBus()

    # 🎓 SOVEREIGN KNOWLEDGE TRANSFER: تحميل أوزان الفلاش باك
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    FLASHBACK_KARMA_PATH = os.path.join(project_root, "data", "karma_ledger_bull_run_canvas_TF_15m.json")
    LIVE_KARMA_PATH      = os.path.join(project_root, "data", "karma_ledger_live.json")

    import shutil
    if os.path.exists(FLASHBACK_KARMA_PATH) and not os.path.exists(LIVE_KARMA_PATH):
        shutil.copy(FLASHBACK_KARMA_PATH, LIVE_KARMA_PATH)
        logger.console("🎓 [TRANSFER] Flashback training weights loaded into Live System!")
    elif os.path.exists(LIVE_KARMA_PATH):
        logger.console("📚 [LIVE] Existing live karma detected — using live weights.")
    else:
        logger.console("🆕 [LIVE] No flashback training found — starting fresh.")

    karma = KarmaLedger(storage_path=LIVE_KARMA_PATH)
    
    # 🎯 Event-Driven Court System Components
    event_detector = SwingEventDetector(symbol="BTCUSDT")
    trigger_queue = CourtTriggerQueue(cooldown_minutes=15)  # ✅ 15m Cooldown
    candle_monitor = SovereignCandleMonitor(timeframe_minutes=15)  # ✅ 15m Timeframe

    # 🏆 محركات الأحداث الذهبية (BOS + ORDER_BLOCK + SwingMACD + CHOP)
    uranus_golden    = UranusLibrary()
    uranus_golden.swing_len = 5
    swingmacd_golden = SwingMACD_Sovereign_V4()
    macd_signals_engine = MACDSignalsEngine()
    
    logger.console("🎯 Event-Driven Court System activated")
    logger.info(f"   → Cooldown: 15 minutes between sessions")
    logger.info(f"   → Trigger: 15m Swing formations only")
    logger.info(f"   → Log file: logs/reign_v3_event.log")
    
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

    # 2. 👑 تحميل نفس القاضي الفائز في جلسات الفلاش باك (Strategy_Judge_Sovereign_V4_Supreme)
    logger.info("🧩 جاري تهيئة القاضي السيادي V4 Supreme (نفس قاضي الفلاش باك)...")
    judge_agent = Strategy_Judge_Sovereign_V4_Supreme("Judge_Sovereign_V4_Supreme", bus)
    await judge_agent.setup()
    # تحميل الوزن من الكارما إذا وُجد — وإلا استخدام وزن الفلاش باك الافتراضي (100.0)
    trained_weight = karma.judges_weights.get("Judge_Sovereign_V4_Supreme", 100.0)
    judge_agent.weight = trained_weight
    judges = [judge_agent]

    # 📊 طباعة أوزان القضاة المحمّلة
    logger.console("📊 [KARMA] Loaded judge weights from flashback training:")
    for jname, jweight in karma.judges_weights.items():
        status = "✅ ACTIVE" if jweight >= karma.BAN_THRESHOLD else "⛔ BANNED"
        logger.console(f"   → {jname}: {jweight:.2f} {status}")

    # 🌟 REINFORCEMENT LAYER: يستكمل التعلم من الأنماط الذهبية
    patterns_path = os.path.join(project_root, "data", "golden_patterns.json")
    active_judge_ids = [getattr(j, 'name', j.__class__.__name__) for j in judges]
    reinforcement = ReinforcementLayer(
        karma_ledger=karma,
        patterns_path=patterns_path,
        active_judges=active_judge_ids,
    )
    if reinforcement.golden_patterns:
        logger.console(f"🌟 [REINFORCEMENT] {len(reinforcement.golden_patterns)} golden patterns loaded from flashback!")
    else:
        logger.console("🆕 [REINFORCEMENT] No golden patterns yet — will build from live trades.")

    logger.console(f"⚔️ Active Judge: Judge_Sovereign_V4_Supreme | Weight: {judge_agent.weight:.2f}")

    # 🛑 Wave Oracle (Background)
    wave_oracle = WaveJudge("WaveOracle", bus)

    if not judges:
        logger.critical("⚠️ لم يتم العثور على أي قاضٍ!")
    
    # 3. تشكيل المجلس والمنظومة التنفيذية
    executor_live = BinanceExecutorV3(api_key=API_KEY, api_secret=API_SECRET, dry_run=False, testnet=Use_Testnet)
    
    
    # 3.2 المحاكي (Simulator)
    simulator = SovereignExchange("VirtualExchange", bus, initial_balance=10000.0)
    
    # 3.3 بوابة التنفيذ (Gate) - تقرر Live أو Simulator
    gate = SovereignGate(bus, executor_live, simulator, mode="SIMULATOR", leverage=LEVERAGE)
    logger.info(f"🎛️ Execution Gate Mode: {gate.mode}")
    
    # 3.4 التسجيل التاريخي
    recorder = JudicialRecorderDB()
    
    # 3.5 المجلس النهائي
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 🧠 COGNITIVE LAYER (Phase 1: ReAct Archivist)
    from src.intelligence.cognition.archivist import CognitionArchivist
    cognition_active = True # Feature Flag
    archivist = None
    if cognition_active:
        archivist = CognitionArchivist(bus)
        asyncio.create_task(archivist.start())
        logger.console("🧠 Cognition Archivist deployed as a Sidecar.")

    # 3.6 Position Manager
    from src.court.position_manager import PositionManager
    position_manager = PositionManager(karma)
    
    # Dashboard Setup
    import json
    monitor_path = os.path.join(os.path.dirname(__file__), "..", "src", "lab", "monitor.json")
    monitor_data = {
        "history": [],
        "trades": [],
        "weights": {j.name: [] for j in judges},
        "balance": []
    }
    
    with open(monitor_path, "w") as f:
        json.dump(monitor_data, f)
        
    logger.info(f"📺 تم ضبط تردد البث إلى لوحة القيادة: {monitor_path}")
    
    def render_cli_chart(symbol):
        """رسم الشارت في الطرفية."""
        if not ENABLE_CHART or not monitor_data["history"]:
            return
        
        try:
            import plotext as plt
            # تحويل البيانات لتنسيق plotext
            h = monitor_data["history"][-40:] # آخر 40 شمعة
            dates = [x["time"].split()[-1] for x in h] # الوقت فقط
            indices = list(range(len(dates)))
            
            ohlc = {
                "Open": [x["open"] for x in h],
                "High": [x["high"] for x in h],
                "Low": [x["low"] for x in h],
                "Close": [x["close"] for x in h]
            }
            
            plt.clf()
            plt.theme("dark")
            plt.title(f"🚀 ArenaFlows Live: {symbol} (Latest 40 Candles)")
            # استخدام المؤشرات للرسم والتواريخ للملصقات
            plt.candlestick(indices, ohlc)
            plt.xticks(indices[::5], dates[::5])
            
            plt.xlabel("Time")
            plt.ylabel("Price")
            plt.show()
            # إضافة سطر فارغ لمنع الالتصاق بالسجلات القادمة
            logger.console("\n" + "-"*30 + "\n")
        except Exception as e:
            logger.debug(f"Chart rendering error: {e}")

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
                        monitor_data["history"] = []
                        monitor_data["balance"] = []
                        for k in monitor_data["weights"]:
                            monitor_data["weights"][k] = []
                        current_active_symbol = new_sym
        except Exception as e:
            logger.debug(f"Failed to refresh active symbol: {e}")

    refresh_active_symbol()

    async def execute_judicial_session(current_time):
        """
        ⚖️ النواة التنفيذية للمحكمة (Judicial Execution Core)
        يمكن استدعاؤها من نبضة الشمعة (Heartbeat) أو فور رصد حدث ذهبي (Immediate).
        """
        nonlocal trigger_queue, council, karma, executor, position_manager
        
        # 0. التحقق من القرار السيادي
        if not COUNCIL_ACTIVE:
            logger.info("⏸️ Council is HALTED by Sovereign Decree.")
            return

        # 1. التحقق من وجوب الانعقاد (الأحداث + التبريد)
        if not trigger_queue.should_convene_court(current_time):
            return

        # 2. الحصول على سبب الانعقاد
        trigger_reason = trigger_queue.get_trigger_reason(current_time)
        logger.console(f"⚖️ Court convening due to: {trigger_reason.primary_event.event_type.value if trigger_reason else 'EVENTS'}")
        
        # 3. جلب الأسعار والوعي
        prices = market_source.get_current_prices()
        current_price = prices.get("BTCUSDT", 0)
        await karma.audit_pending_votes(prices)
        
        binance_pos = await executor.get_position("BTCUSDT")
        virtual_pos = position_manager.get_virtual_position("BTCUSDT", current_price)
        awareness = binance_pos if (binance_pos and binance_pos.get('side')) else virtual_pos

        # 4. تحديث لوحة القيادة (Dashboard)
        try:
            ts_str = current_time.strftime("%Y-%m-%d %H:%M")
            monitor_data["history"].append({"time": ts_str, "price": current_price})
            monitor_data["balance"].append({"time": ts_str, "usdt": 5000}) # تم تقريب الرقم للتبسيط
            for j in judges:
                w = await karma.get_judge_weight(j.name)
                monitor_data["weights"][j.name].append(w)
            with open(monitor_path, "w") as f:
                json.dump(monitor_data, f)
            logger.info(f"📡 Snapshot sent to Dashboard @ {ts_str}")
        except: pass

        # 5. 🔥 انعقاد المجلس السيادي
        await council.convene(prices, position=awareness, trigger_reason=trigger_reason)

        # 🧬 تسجيل قرار المحكمة (Decision)
        sequencer.sequence("DECISION", {
            "trigger": str(trigger_reason),
            "price": current_price,
            "position": awareness.get('side', 'NONE') if awareness else 'NONE'
        })

        # 6. تفريغ الطابور وتحديث وقت الإغلاق
        trigger_queue.clear_queue(current_time)
        logger.info(f"✅ Court session completed immediately after event.")

    # --- Event-Driven Court Job ---
    async def on_candle_close(candle_time):
        """
        🎯 Heartbeat Check
        يتم استدعاؤها كل 15 دقيقة للتأكد من عدم ضياع أي أحداث عادية.
        """
        # محاولة الانعقاد الروتيني
        if trigger_queue.get_pending_count() > 0:
            await execute_judicial_session(candle_time)
        else:
            skip_reason = trigger_queue.get_skip_reason(candle_time)
            logger.info(f"⏭️ [HEARTBEAT @ {candle_time.strftime('%H:%M')}] {skip_reason}")

    # ربط Candle Monitor بـ Callback
    candle_monitor.set_callback(on_candle_close)
    logger.console("📡 Candle monitor callback registered")

    # --- Real-Time Stream Logic ---
    sent_events_registry = set()  # ✅ لمنع تكرار إرسال الأحداث لنفس الشمعة
    warmup_notified = False       # ✅ لتنبيه المستخدم بانتهاء الـ Warm-up

    async def monitor_feed(event):
        """تحديث بيانات لوحة القيادة + كشف الأحداث."""
        try:
            payload = event.payload

            # Skip historical data
            if payload.get("is_history"):
                return

            symbol = payload.get("symbol")
            refresh_active_symbol()

            # ✅ تنبيه بانتهاء فترة الـ Warm-up (أول بيانات حية تصل)
            nonlocal warmup_notified, sent_events_registry
            if not payload.get("is_history") and not warmup_notified:
                warmup_notified = True
                logger.console("🔥 [SYSTEM] Historical synchronization COMPLETE. Sovereign System is now ACTIVE and Monitoring.")

            tf = payload.get("timeframe", "")

            # ✅ FIX: معالجة شمعات 15m لتشغيل المجلس (قبل أي return آخر)
            if tf == "15m":
                try:
                    raw_ts = payload.get("timestamp")
                    dt_obj = datetime.fromisoformat(raw_ts)

                    # كشف الـ Swings من بيانات 15m
                    df_15m = warehouse.get_df(symbol, "15m")
                    if df_15m is not None and len(df_15m) >= 50:
                        df_recent = df_15m.tail(100) if len(df_15m) > 100 else df_15m
                        
                        # 0. Swings Detection
                        events = event_detector.detect_events(
                            df_recent,
                            current_price=payload.get("close"),
                            current_time=dt_obj
                        )
                        for evt in events:
                            # ✅ Debouncing: منع تكرار الأحداث الهيكلية لنفس الشمعة
                            evt_key = (symbol, tf, evt.event_type.value, dt_obj.isoformat())
                            if evt_key not in sent_events_registry:
                                trigger_queue.add_event(evt)
                                warehouse.add_event(evt)
                                sent_events_registry.add(evt_key)
                                logger.info(f"📢 Swing detected: {evt.event_type.value} @ {evt.price:.2f}")
                                
                                # 🧬 تسجيل التحور الجيني (Mutation)
                                sequencer.sequence("MUTATION", {
                                    "symbol": symbol,
                                    "type": evt.event_type.value,
                                    "price": evt.price,
                                    "time": dt_obj.isoformat()
                                })

                                # ✅ Immediate Judicial Reaction (IJR) for ANY Swing Event
                                logger.console(f"🚀 [IJR] Swing detected ({evt.event_type.value})! Attempting immediate court...")
                                await execute_judicial_session(dt_obj)

                        # 1. Golden Trigger Engine (Uranus, SwingMACD, MACDSignals)
                        has_golden = False
                        current_price_val = float(payload.get("close", 0))
                        current_idx_g     = len(df_15m)

                        try:
                            # ── Uranus (BOS/OB) ──
                            uranus_evts = uranus_golden.process_candle(df_15m, current_idx_g - 1) if current_idx_g > 10 else []
                            logger.debug(f"[URANUS] Raw events: {uranus_evts}")
                            for uev in (uranus_evts or []):
                                uev_type = str(getattr(uev, 'type', ''))
                                # if 'BOS' in uev_type.upper():
                                if 'BOS' in uev_type.upper():
                                    evt_type = EventType.STRUCTURE_BREAK_BULL if 'UP' in str(getattr(uev,'direction','')).upper() else EventType.STRUCTURE_BREAK_BEAR
                                elif 'ORDER_BLOCK' in uev_type.upper():
                                    evt_type = EventType.ORDER_BLOCK
                                else:
                                    continue

                                # ✅ Debouncing: منع التكرار لنفس الشمعة
                                evt_key = (symbol, tf, evt_type.value, dt_obj.isoformat())
                                if evt_key not in sent_events_registry:
                                    has_golden = True
                                    trigger_queue.add_event(CourtEvent(
                                        event_type=evt_type,
                                        symbol=symbol, timestamp=dt_obj, price=current_price_val, priority=3, metadata={"source": "URANUS_BOS" if 'BOS' in uev_type.upper() else "URANUS_OB"}
                                    ))
                                    warehouse.add_event(CourtEvent(
                                        event_type=evt_type,
                                        symbol=symbol, timestamp=dt_obj, price=current_price_val, priority=3, metadata={"source": "URANUS_BOS" if 'BOS' in uev_type.upper() else "URANUS_OB"}
                                    ))
                                    logger.info(f"📋 CURRENT QUEUE: {[e.event_type.value for e in trigger_queue.pending_events]}")
                                    sent_events_registry.add(evt_key)
                                    logger.console(f"🌟 [GOLDEN] Uranus event detected! ({evt_type.value})")

                            # ── SwingMACD V4 ──
                            if len(df_15m) > 30:
                                ind_g = swingmacd_golden.calculate(df_15m.tail(100), output_format='dataclass')
                                ctx_g = ind_g.get('market_context') if ind_g else None
                                if ctx_g and float(getattr(ctx_g, 'confidence', 0) or 0) >= 0.70:
                                    evt_type = EventType.STRUCTURE_BREAK_BULL if str(getattr(ctx_g,'trend','')).upper() == 'BULLISH' else EventType.STRUCTURE_BREAK_BEAR
                                    
                                    # ✅ Debouncing
                                    evt_key = (symbol, tf, evt_type.value, dt_obj.isoformat())
                                    if evt_key not in sent_events_registry:
                                        has_golden = True
                                        trigger_queue.add_event(ce := CourtEvent(
                                            event_type=evt_type,
                                            symbol=symbol, timestamp=dt_obj, price=current_price_val, priority=2, metadata={"source": "SWINGMACD_V4"}
                                        ))
                                        warehouse.add_event(ce)
                                        sent_events_registry.add(evt_key)
                                        logger.console(f"🌟 [GOLDEN] Trend Alignment detected! ({evt_type.value})")

                            # ── MACD SIGNALS ──
                            macd_sigs = macd_signals_engine.detect(df_15m)
                            if macd_sigs:
                                for msig in macd_sigs:
                                    evt_type = EventType.MACD_DIVERGENCE if 'DIV' in msig.signal_type.value.upper() else EventType.MACD_BULLISH_CROSS
                                    
                                    # ✅ Debouncing
                                    evt_key = (symbol, tf, evt_type.value, dt_obj.isoformat())
                                    if evt_key not in sent_events_registry:
                                        has_golden = True
                                        trigger_queue.add_event(ce := CourtEvent(
                                            event_type=evt_type,
                                            symbol=symbol, timestamp=dt_obj, price=current_price_val, priority=2, metadata={"source": "MACD"}
                                        ))
                                        warehouse.add_event(ce)
                                        sent_events_registry.add(evt_key)
                                        logger.console(f"📡 [MACD] Signal detected: {msig.signal_type.value} @ {current_price_val:.2f}")

                            # 🧹 تنظيف السجل (حافظ على آخر 50 مفتاح لمنع التضخم)
                            if len(sent_events_registry) > 50:
                                # تحويل لمجموعة جديدة بها آخر 20 عنصر فقط
                                sent_events_registry = set(list(sent_events_registry)[-20:])

                        except Exception as ge: logger.warning(f"⚠️ [GOLDEN ERROR] Detector failed: {ge}")

                        # ✅ Immediate Judicial Reaction (IJR)
                        # إذا رُصد حدث ذهبي، نحاول عقد المحكمة فوراً دون انتظار إغلاق الشمعة
                        if has_golden:
                            logger.console("🚀 [IJR] Golden Trigger detected! Attempting immediate court...")
                            await execute_judicial_session(dt_obj)
                        elif trigger_queue.get_pending_count() > 0:
                            # حتى لو لم يكن حدثاً ذهبياً، إذا وُجدت أحداث في الطابور، نفعل IJR لضمان سرعة رد الفعل
                            logger.console(f"⚡ [IJR] Pending events in queue ({trigger_queue.get_pending_count()}). Attempting court...")
                            await execute_judicial_session(dt_obj)

                    # Heartbeat
                    await candle_monitor.check_candle_close(dt_obj)
                    # ❗ لا تضع هنا logger — الذي في candle_monitor نفسه يسجّل عند الإغلاق فعلاً

                except Exception as e:
                    logger.error(f"❌ [CRITICAL] 15m Candle Processing Error: {e}")
                return  # لا نحتاج معالجة العرض لشمعات 15m

            # Filter: 5m timeframe for display only
            if tf != "5m":
                return

            raw_ts = payload.get("timestamp")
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

            # Update-or-Append Logic
            if monitor_data["history"]:
                last_candle = monitor_data["history"][-1]
                if last_candle["time"] == display_time:
                    monitor_data["history"][-1] = candle_entry
                else:
                    monitor_data["history"].append(candle_entry)
            else:
                monitor_data["history"].append(candle_entry)

            # Memory trim
            if len(monitor_data["history"]) > 200:
                monitor_data["history"] = monitor_data["history"][-200:]
                monitor_data["balance"] = monitor_data["balance"][-200:]
                for k in monitor_data["weights"]:
                     monitor_data["weights"][k] = monitor_data["weights"][k][-200:]

            # Balance tracking
            balance = 3000
            current_bal_entry = {"time": display_time, "usdt": balance}
            if monitor_data["balance"]:
                if monitor_data["balance"][-1]["time"] == display_time:
                     monitor_data["balance"][-1] = current_bal_entry
                else:
                     monitor_data["balance"].append(current_bal_entry)
            else:
                monitor_data["balance"].append(current_bal_entry)

            # Weights
            for j in judges:
                current_w = 1.0
                if monitor_data["weights"][j.name]:
                    current_w = monitor_data["weights"][j.name][-1]
                if monitor_data["weights"][j.name] and len(monitor_data["weights"][j.name]) == len(monitor_data["history"]):
                     monitor_data["weights"][j.name][-1] = current_w
                elif monitor_data["weights"][j.name] and len(monitor_data["weights"][j.name]) > len(monitor_data["history"]):
                     pass
                else:
                     monitor_data["weights"][j.name].append(current_w)

            # Write to file
            with open(monitor_path, "w") as f:
                json.dump(monitor_data, f)
            
            # --- Live Chart Update ---
            if ENABLE_CHART:
                render_cli_chart(symbol)
            
            # --- Broadcast Update for CLI ---
            await bus.publish("monitor.update", {
                "balance": balance,
                "weights": {j.name: monitor_data["weights"][j.name][-1:] for j in judges}
            }, sender="ReignV3.Monitor")

        except Exception as e:
            pass  # Ignore write collisions

    # الاشتراك في قناة السوق
    bus.subscribe("market.ohlcv", monitor_feed)
    bus.subscribe("market.ohlcv", lambda e: warehouse.update_candle(e.payload))
    logger.info("📡 تم الاشتراك في بث الأسعار (Warehouse & Monitor + Event Detector Attached).")

    # 5. مصدر البيانات
    symbols = ["BTCUSDT"]
    intervals = ["15m"]
    
    market_source = BinanceLiveAgent("RealityGate", bus, symbols, intervals)
    
    # 7. معالج المراسيم (Modular Decree Hook)
    decree_ctx = {"COUNCIL_ACTIVE": COUNCIL_ACTIVE} # سياق مشترك لمشاركة حالة المجلس
    decree_manager = DecreeManager(bus, judges, karma, trigger_queue, decree_ctx)

    async def handle_decree(event):
        command_raw = event.payload.get("command", "").strip()
        logger.console(f"⚔️ استلام مرسوم سيادي: {command_raw}")
        await decree_manager.execute(command_raw)
        
        # مزامنة الحالة للمحرك الأساسي (في حال تغيرت بداخل الميدل وير)
        nonlocal COUNCIL_ACTIVE
        COUNCIL_ACTIVE = decree_ctx["COUNCIL_ACTIVE"]

    bus.subscribe("decree.execute", handle_decree)

    # 8. خوارزمية النبض
    async def pulse_heart():
        while True:
            await bus.publish("system.heartbeat", {"status": "ALIVE", "time": datetime.now().isoformat()}, "Sovereign_Core")

            # ✅ FIX: بث الرصيد الحقيقي من المحاكي (monitor.update)
            real_balance = simulator.get_total_equity()
            await bus.publish("monitor.update", {"balance": round(real_balance, 2)}, "Sovereign_Core")

            # ✅ FIX: بث وزن القاضي الحقيقي لعرضه في الـ CLI (karma.update)
            judge_karma = karma.judges_weights.get("Judge_Sovereign_V4_Supreme", 1.0)
            await bus.publish("karma.update", {"karma": round(judge_karma, 2)}, "Sovereign_Core")

            # ✅ FIX: بث المركز الحقيقي من المحاكي
            real_pos = simulator.get_position("BTCUSDT")
            if real_pos and real_pos.get("side") and real_pos.get("side") != "NONE":
                current_btc_price = simulator.current_prices.get("BTCUSDT", real_pos.get("entry_price", 0))
                entry = real_pos.get("entry_price", 0)
                pnl_pct = 0.0
                if entry > 0 and current_btc_price > 0:
                    if real_pos["side"] == "LONG":
                        pnl_pct = (current_btc_price - entry) / entry * 100
                    else:
                        pnl_pct = (entry - current_btc_price) / entry * 100
                positions = [{
                    "symbol": "BTCUSDT",
                    "side": real_pos["side"],
                    "entry": round(entry, 2),
                    "size": round(real_pos.get("amount", 0.0), 4),
                    "pnl": round(pnl_pct, 2)
                }]
            else:
                positions = []  # لا توجد مراكز مفتوحة

            await bus.publish("monitor.positions", {"positions": positions}, "Sovereign_Core")
            await asyncio.sleep(5)

    # 9. التشغيل
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(market_source.run()),
        asyncio.create_task(simulator.run()),
        asyncio.create_task(wave_oracle.run()),
        # ❌ scheduler.start() REMOVED
        asyncio.create_task(pulse_heart())
    ]
    
    # تشغيل القضاة
    for judge in judges:
        if hasattr(judge, 'run'):
            tasks.append(asyncio.create_task(judge.run()))
        else:
            logger.info(f"⚖️ Passive Judge Registered: {getattr(judge, 'id', 'Unknown')}")
    
    logger.info("✅ جميع الأنظمة تعمل. Event-Driven Court ready.")
    logger.console("\n" + "="*50)
    logger.console("🚀 SOVEREIGN SYSTEM IS LIVE (Event-Driven)")
    logger.console("🎯 Court Mode: Swing-Triggered + 15m Cooldown")
    logger.console("⏳ Waiting for market structure events...")
    logger.console("Press Ctrl+C to stop.")
    logger.console("="*50 + "\n")
    
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.console("🛑 إيقاف النظام...")
    except asyncio.CancelledError:
        logger.info("🛑 تم إلغاء المهام...")
    finally:
        logger.info("🧹 جاري تنظيف الموارد...")
        
        # حفظ البيانات
        try:
            with open(monitor_path, "w") as f:
                json.dump(monitor_data, f)
            logger.info("💾 تم حفظ بيانات المراقبة")
        except Exception as e:
            logger.error(f"⚠️ فشل حفظ البيانات: {e}")
        
        # إيقاف الـ Bus
        try:
            await bus.stop()
            logger.info("🚦 تم إيقاف Message Bus")
        except Exception as e:
            logger.error(f"⚠️ خطأ أثناء إيقاف Bus: {e}")
        
        # إغلاق الـ Executor
        try:
            await executor.close()
            logger.info("🔌 تم إغلاق Executor")
        except Exception as e:
            logger.error(f"⚠️ خطأ أثناء إغلاق Executor: {e}")
        
        # إلغاء جميع المهام
        cancelled_count = 0
        for t in tasks:
            if not t.done():
                t.cancel()
                cancelled_count += 1
        
        if cancelled_count > 0:
            logger.info(f"🗑️ تم إلغاء {cancelled_count} مهمة")
            # انتظار إتمام الإلغاء
            await asyncio.gather(*tasks, return_exceptions=True)
        
        logger.console("✅ تم إيقاف النظام بشكل كامل.")

if __name__ == "__main__":
    import signal
    
    shutdown_initiated = False
    
    def signal_handler(signum, frame):
        """معالج إشارة الإيقاف (Ctrl+C)."""
        global shutdown_initiated
        if not shutdown_initiated:
            shutdown_initiated = True
            logger.console("⚠️ تم استلام إشارة الإيقاف (Ctrl+C)، جاري الإغلاق النظيف...")
            raise KeyboardInterrupt()
    
    # تسجيل معالج الإشارات
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("✅ تم إيقاف النظام بشكل نظيف.")

