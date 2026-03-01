"""
👑 حكم السيادة - الإصدار الرابع - نسخة "الوميض المباشر" (Reign of Sovereign V4 - Live Flashback Edition)
🎯 FULL TRANSPARENCY & EVERY-CANDLE JUDICIAL COUNCIL

التحسينات في V4.1:
- ✅ Flashback Alignment: استدعاء القضاة عند إغلاق **كل شمعة 15 دقيقة** بلا استثناء.
- ✅ Black Box: تسجيل شفاف لكل شمعة (Detected Swings, Indicators, Council Verdict).
- ✅ Judicial Alignment: القضاة الثلاثة (Supreme, SwingMACD, IctMidnight).
- ✅ No Gates: إلغاء Cooldown و TriggerQueue لضمان المراقبة اللصيقة كما في الفلاش باك.
"""
import asyncio
import logging
import sys
import os
import argparse
import json
import winsound  # [NEW] للإنذار الصوتي على ويندوز
from datetime import datetime
from typing import Optional, List, Dict

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.binance_live import BinanceLiveAgent
from src.agents.binance_executor_v3 import BinanceExecutorV3

# 🎯 Intelligence Tools
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary, MarketStructureEvent
from src.core.candle_monitor import SovereignCandleMonitor

from src.court2.council import CouncilSession
from src.court2.data_warehouse import warehouse
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.agents.conan import ConanAgent
from src.court.position_manager import PositionManager

# 🏛️ القضاة المعتمدون (Sovereign Judges)
from src.strategies.active.Judge_Sovereign_V4_Supreme import Strategy_Judge_Sovereign_V4_Supreme
from src.strategies.active.Judge_Sovereign_SwingMACD import Judge_Sovereign_SwingMACD
from src.strategies.active.Judge_IctMidnight import Judge_IctMidnight

# ==============================================================================
# 🏛️ PROCLAMATION LOGGING SYSTEM
# ==============================================================================
PROCLAMATION_LEVEL = 25
logging.addLevelName(PROCLAMATION_LEVEL, "PROCLAMATION")

def _console(self, message, *args, **kwargs):
    if self.isEnabledFor(PROCLAMATION_LEVEL):
        self._log(PROCLAMATION_LEVEL, message, args, **kwargs)

logging.Logger.console = _console

log_format = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/reign_v4_live_flashback.log", encoding="utf-8")
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter(log_format))

console_handler = logging.StreamHandler()
console_handler.setLevel(PROCLAMATION_LEVEL)
console_handler.setFormatter(logging.Formatter(log_format))

logging.basicConfig(level=logging.INFO, handlers=[file_handler, console_handler])
logger = logging.getLogger("ReignV4.LiveFlashback")

# ==============================================================================
# 🏛️ EventCaptureLayer (Live Full Transparency)
# ==============================================================================
class EventCaptureLayer:
    """طبقة الشفافية الكاملة - تسجل كل شمعة وكل تفاصيل المداولات"""
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.candle_events_path = os.path.join(output_dir, "live_candle_events.jsonl")
        self.trade_causation_path = os.path.join(output_dir, "live_trade_causation.jsonl")
        self.summary_path = os.path.join(output_dir, "live_flashback_summary.log")
        
        self.open_trade: Optional[dict] = None

    def log_candle(self, record: dict):
        with open(self.candle_events_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def open_trade_record(self, trade_id, direction, price, events):
        self.open_trade = {
            "trade_id": trade_id,
            "entry_time": datetime.now().isoformat(),
            "direction": direction,
            "entry_price": price,
            "entry_events": events
        }
        logger.console(f"📥 [BLACK_BOX] Trade Opened: {direction} @ {price}")

    def close_trade_record(self, price, pnl, exit_events):
        if not self.open_trade: return
        self.open_trade.update({
            "exit_time": datetime.now().isoformat(),
            "exit_price": price,
            "pnl": round(pnl, 4),
            "exit_events": exit_events
        })
        with open(self.trade_causation_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(self.open_trade, ensure_ascii=False) + "\n")
        
        icon = "✅" if pnl > 0 else "❌"
        with open(self.summary_path, "a", encoding="utf-8") as f:
            f.write(f"{icon} Trade {self.open_trade['trade_id']} | PnL: {pnl:.2f}\n")
        
        logger.console(f"📤 [BLACK_BOX] Trade Closed: PnL {pnl:.2f}")
        self.open_trade = None

# ==============================================================================
# 🚀 SOVEREIGN EXECUTION ENGINE
# ==============================================================================
async def main():
    logger.console("👑 Sovereign V4 - Live Flashback Edition Starting...")
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="SIMULATOR", choices=["LIVE", "SIMULATOR"], help="Execution Mode")
    cli_args, _ = parser.parse_known_args()
    
    # 1. Core Infrastructure
    bus = MessageBus()
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # Data Paths
    LIVE_KARMA_PATH = os.path.join(project_root, "data", "karma_ledger_v4_live.json")
    COURT_REPORT_DIR = os.path.join(project_root, "data", "court_live", "v4")
    
    karma = KarmaLedger(storage_path=LIVE_KARMA_PATH)
    capture = EventCaptureLayer(COURT_REPORT_DIR)
    
    # Intelligence Engines
    uranus = UranusLibrary()
    indicator_engine = SwingMACD_Sovereign_V4()
    
    # 2. Mandated Council
    judges = []
    
    # V4 Supreme
    j_supreme = Strategy_Judge_Sovereign_V4_Supreme("Judge_Sovereign_V4_Supreme", bus)
    await j_supreme.setup()
    j_supreme.weight = karma.judges_weights.get("Judge_Sovereign_V4_Supreme", 100.0)
    judges.append(j_supreme)

    # SwingMACD
    # j_swing = Judge_Sovereign_SwingMACD("Judge_Sovereign_SwingMACD", bus)
    # await j_swing.setup()
    # j_swing.weight = karma.judges_weights.get("Judge_Sovereign_SwingMACD", 100.0)
    # judges.append(j_swing)

    # ICT Midnight
    # j_ict = Judge_IctMidnight("Judge_IctMidnight", bus)
    # await j_ict.setup()
    # j_ict.weight = karma.judges_weights.get("Judge_IctMidnight", 100.0)
    # judges.append(j_ict)

    logger.console(f"🏛️ Judicial Council Aligned: {[j.name for j in judges]}")

    # 3. Monitors & Security
    candle_monitor = SovereignCandleMonitor(timeframe_minutes=15)
    conan = ConanAgent("Conan", bus)
    asyncio.create_task(conan.run())

    # 4. Config & Gate
    try:
        from config_sovereign import API_KEY, API_SECRET, Use_Testnet, LEVERAGE
    except ImportError:
        logger.critical("❌ config_sovereign.py missing!")
        return

    executor_live = BinanceExecutorV3(api_key=API_KEY, api_secret=API_SECRET, dry_run=False, testnet=Use_Testnet)
    simulator = SovereignExchange("VirtualExchange", bus, initial_balance=50000.0)
    gate = SovereignGate(bus, executor_live, simulator, mode=cli_args.mode, leverage=LEVERAGE)
    recorder = JudicialRecorderDB()
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    position_manager = PositionManager(karma)

    # 5. ⚡ THE FLASHBACK TRIGGER (EVERY CANDLE)
    async def on_candle_close(candle_time):
        """
        ينعقد المجلس عند كل إغلاق شمعة 15 دقيقة، تماماً كما في نظام الفلاش باك الشامل.
        """
        logger.console(f"⚖️ Candle Closed @ {candle_time.strftime('%H:%M')} | Convening Council (Flashback Logic)")
        
        symbol = "BTCUSDT"
        df_15m = warehouse.get_df(symbol, "15m")
        if df_15m is None or len(df_15m) < 10:
            logger.warning("⚠️ Insufficient data in warehouse to convene.")
            return

        prices = {symbol: df_15m["close"].iloc[-1]}
        current_price = prices[symbol]

        # ── 1. Uranus structural detection
        struct_events = uranus.process_candle(df_15m, len(df_15m) - 1)
        
        # ── 2. Sniper detection (Sweeps)
        sniper_events = [] # Placeholder for live sniper logic if needed
        
        # ── 3. Indicator calculation
        ind_results = indicator_engine.calculate(df_15m, include_waves=True, output_format="dataclass")

        # ── 4. Position awareness
        pos = await gate.executor.get_position(symbol) if cli_args.mode == "LIVE" else simulator.get_position(symbol)
        
        # ── 5. COUNCIL CONVENE
        await council.convene(prices, position=pos)
        
        # ── 5.1 JUDICIAL CONFLICT ALERT [NEW]
        if hasattr(council, 'last_votes') and council.last_votes:
            has_buy = any(v.decision == "BUY" for v in council.last_votes)
            has_sell = any(v.decision == "SELL" for v in council.last_votes)
            
            if has_buy and has_sell:
                logger.console("⚠️ [🚨 ALARM] JUDICIAL CONFLICT DETECTED! (One Judge said BUY, another said SELL)")
                # إطلاق سلسلة من النغمات التنبيهية
                for _ in range(3):
                    winsound.Beep(1000, 200) # تردد 1000 هرتز لمدة 200 ميللي ثانية
                    winsound.Beep(1500, 200)
        
        # ── 6. DATA CAPTURE (The Black Box)
        verdict = council.last_verdict if hasattr(council, 'last_verdict') else {}
        
        # تحويل الأحداث إلى صيغة قابلة للحفظ
        detected = []
        for ev in struct_events:
            ev_type = getattr(ev, 'type', 'STRUCT')
            # التأكد من تحويل الـ Enum إلى نص ليكون قابلاً للحفظ في JSON
            from enum import Enum
            if isinstance(ev_type, Enum):
                ev_type = ev_type.value
                
            detected.append({
                "type": str(ev_type), 
                "direction": getattr(ev, 'direction', 'NONE') if hasattr(ev, 'direction') else getattr(ev, 'subtype', 'NONE'), 
                "src": "uranus"
            })
        
        candle_record = {
            "timestamp": candle_time.isoformat(),
            "price": current_price,
            "detected_events": detected,
            "indicator_state": str(getattr(ind_results, 'market_context', 'N/A')),
            "council_verdict": verdict,
            "votes": [str(v) for v in council.last_votes] if hasattr(council, 'last_votes') else []
        }
        capture.log_candle(candle_record)

        # ── 7. TRADE CAUSATION RECORDING
        # إذا تم فتح أو إغلاق صفقة، يتم تسجيل السبب
        if verdict.get("direction") in ["BUY", "SELL"] and not capture.open_trade:
            capture.open_trade_record(f"T{datetime.now().strftime('%M%S')}", verdict["direction"], current_price, detected)
        elif verdict.get("direction") == "EXIT" and capture.open_trade:
             # حساب PnL افتراضي للتسجيل
             entry = capture.open_trade["entry_price"]
             pnl = (current_price - entry) if capture.open_trade["direction"] == "BUY" else (entry - current_price)
             capture.close_trade_record(current_price, pnl, detected)

        logger.info(f"✅ Transparency Locked for candle {candle_time.strftime('%H:%M')}")

    candle_monitor.set_callback(on_candle_close)

    # 6. Stream Integration
    async def monitor_feed(event):
        payload = event.payload
        # if payload.get("is_history"): return # MODIFIED: Allow history to fill warehouse for immediate council convene
        
        warehouse.update_candle(payload)
        
        if payload.get("timeframe") == "15m":
            dt_obj = datetime.fromisoformat(payload.get("timestamp"))
            # تنظيم الوتيرة: لا تطلق المجلس إذا كانت البيانات تاريخية (History Backfill)
            # المجلس سينعقد عند أول شمعة حية بعد اكتمال ملء المستودع
            if not payload.get("is_history"):
                await candle_monitor.check_candle_close(dt_obj)

    bus.subscribe("market.ohlcv", monitor_feed)
    market_source = BinanceLiveAgent("RealityGate", bus, ["BTCUSDT"], ["5m", "15m"])

    # 7. Heartbeat
    async def pulse():
        while True:
            await bus.publish("system.heartbeat", {"status": "ALIVE", "time": datetime.now().isoformat()}, "Sovereign_Core")
            await asyncio.sleep(10)

    # 8. Launch
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(market_source.run()),
        asyncio.create_task(simulator.run()),
        asyncio.create_task(pulse())
    ]
    for j in judges:
        if hasattr(j, 'run'): tasks.append(asyncio.create_task(j.run()))

    logger.console(f"🚀 [V4-FLASHBACK-LIVE] Active | Mode: {cli_args.mode}")
    try:
        while True: await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.console("🛑 Shutdown initiated...")
    finally:
        await bus.stop()
        await executor_live.close()

if __name__ == "__main__":
    asyncio.run(main())
