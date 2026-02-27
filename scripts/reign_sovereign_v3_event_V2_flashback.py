"""
👑 حكم السيادة - النسخة التجريبية (Flashback V2 Edition)
🎯 Event-Driven Flashback Simulation System

هذا الملف مخصص لمحاكاة السوق بناءً على بيانات تاريخية مع تفعيل نظام الأحداث البنيوية بالكامل.
يركّز السكريبت على توثيق "مسار الحدث" من الرصد -> الأرشفة -> استدعاء القضاة.

🚨 PROTECTION: No system files modified. Everything localized here.
"""
import asyncio
import logging
import sys
import os
import json
import pandas as pd
from datetime import datetime, timedelta

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.court2.trigger_queue import CourtTriggerQueue
from src.court2.data_warehouse import warehouse
from src.court2.event_types import CourtEvent, EventType
from src.court2.council import CouncilSession
import src.court2.config as court_config
import src.court2.mizan as mizan

# 🔥 Hard-Patch Council Config for Strategic Alignment
court_config.CONSENSUS_THRESHOLD = 0.01 # Allow any signal (match Canvas Export)
mizan.CONSENSUS_THRESHOLD = 0.01 # Direct patch for local copy in mizan.py
court_config.REQUIRED_JUDGES = set() # No blockers
from src.court2.types import MarketVector
from src.intelligence.swing_event_detector import SwingEventDetector
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.libraries.indicators.macd_signals import MACDSignalsEngine
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.strategies.active.Judge_Sovereign_V4_Supreme import Strategy_Judge_Sovereign_V4_Supreme
from src.governor.sovereign_governor import SovereignGovernor

# ==============================================================================
# 📔 COGNITION LOGGING SYSTEM (The Flashback Chronicle)
# ==============================================================================
LOG_FILE = "logs/flashback_cognition_V2.log"
os.makedirs("logs", exist_ok=True)

# مسح ملف السجل القديم لبدء جلسة جديدة
if os.path.exists(LOG_FILE):
    os.remove(LOG_FILE)

logger = logging.getLogger("FlashbackV2")
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
file_handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
logger.addHandler(file_handler)

console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter("🏛️ %(message)s"))
logger.addHandler(console_handler)

def chronicle(msg):
    """تسجيل رسالة في السجل الموحد وفي الكونسول."""
    logger.info(msg)

# ==============================================================================
# 🛠️ FLASHBACK ENGINE
# ==============================================================================

async def main_flashback():
    chronicle("👑 Starting Flashback V2 Simulation...")
    
    # 1. المكونات الأساسية
    bus = MessageBus()
    trigger_queue = CourtTriggerQueue(cooldown_minutes=15)
    detector = SwingEventDetector(symbol="BTCUSDT")
    uranus = UranusLibrary()
    uranus.swing_len = 5
    swingmacd = SwingMACD_Sovereign_V4()
    macd_engine = MACDSignalsEngine()
    
    # تفريغ المخازن لضمان نظافة المحاكاة
    warehouse.buffers = {}
    warehouse.event_store = {}
    
    # 2. القضاء والتنفيذ
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    KARMA_PATH = os.path.join(project_root, "data", "karma_ledger_flashback.json")
    karma = KarmaLedger(storage_path=KARMA_PATH)
    
    simulator = SovereignExchange("VirtualExchange", bus, initial_balance=10000.0)
    gate = SovereignGate(bus, None, simulator, mode="SIMULATOR")
    recorder = JudicialRecorderDB()
    
    governor = SovereignGovernor()
    
    # تهيئة القاضي الأعلى
    supreme_judge = Strategy_Judge_Sovereign_V4_Supreme("Judge_Sovereign_V4_Supreme", bus)
    await supreme_judge.setup()
    supreme_judge.weight = 100.0
    judges = [supreme_judge]
    
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 3. تحميل البيانات التاريخية (آخر أسبوع)
    DATA_PATH = os.path.join(project_root, "data", "parquet_db", "BTCUSDT_15m.parquet")
    if not os.path.exists(DATA_PATH):
        chronicle(f"❌ Data file not found at {DATA_PATH}")
        chronicle("💡 Run: python scripts/download_historical_data.py --symbol BTCUSDT --interval 15m --days 7")
        return
        
    df_data = pd.read_parquet(DATA_PATH)
    df_data.to_csv("docs/flashback_data_15m.csv", index=False)
    df_data['timestamp'] = pd.to_datetime(df_data['timestamp'])
    df_data = df_data.sort_values('timestamp')
    
    # 4. تقسيم البيانات (Warmup + Simulation)
    warmup_size = 200
    if len(df_data) <= warmup_size:
        chronicle("❌ Not enough data for warmup!")
        return
        
    warmup_df = df_data.iloc[:warmup_size]
    simulation_df = df_data.iloc[warmup_size:]
    
    # 🧬 مرحلة الإحماء (Warming up Warehouse & Judges)
    chronicle(f"🧬 Warming up Warehouse with {len(warmup_df)} candles...")
    for i, row in warmup_df.iterrows():
        dt = row['timestamp']
        price = row['close']
        payload = {
            "symbol": "BTCUSDT", "timeframe": "15m", "timestamp": dt.isoformat(),
            "open": row['open'], "high": row['high'], "low": row['low'], 
            "close": price, "volume": row['volume']
        }
        warehouse.update_candle(payload)
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Warmup")
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)
    
    chronicle("🚀 Warmup Complete. Starting Simulation Loop...")
    sent_events_registry = set()
    active_trades = []
    
    # 5. دورة المحاكاة (Simulation Loop)
    for i in range(len(simulation_df)):
        row = simulation_df.iloc[i]
        dt = row['timestamp']
        price = row['close']
        
        # تحديث المستودع بالشمعة الحالية
        candle_payload = {
            "symbol": "BTCUSDT",
            "timeframe": "15m",
            "timestamp": dt.isoformat(),
            "open": row['open'],
            "high": row['high'],
            "low": row['low'],
            "close": price,
            "volume": row['volume']
        }
        warehouse.update_candle(candle_payload)
        simulator.current_prices["BTCUSDT"] = price
        
        # استرجاع البيانات المجمعة للتحليل
        df_context = warehouse.get_df("BTCUSDT", "15m")
        if df_context is None or len(df_context) < 30:
            continue
            
        # 🏛️ [SURGERY] Notify Judges (Local Memory Sync)
        # هذا السطر يضمن أن القاضي "يرى" الشمعة ويحدث ذاكرته الشخصية بالترند
        from src.core.bus import ArenaEvent
        current_payload = candle_payload.copy()
        current_payload["df"] = df_context # إرفاق البيانات التاريخية للتحليل العميق
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=current_payload, sender="FlashbackV2")
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)
            
        # --- الفحص الهيكلي (Detective Layer) ---
        new_events = []
        
        # 🟢 A. Swing Detection
        swings = detector.detect_events(df_context, current_price=price, current_time=dt)
        new_events.extend(swings)
        
        # 🟢 B. Uranus (BOS/OB)
        uranus_results = uranus.process_candle(df_context, len(df_context) - 1)
        for ur_evt in (uranus_results or []):
            u_type = str(getattr(ur_evt, 'type', ''))
            if 'BOS' in u_type.upper():
                etype = EventType.STRUCTURE_BREAK_BULL if 'UP' in str(getattr(ur_evt,'direction','')).upper() else EventType.STRUCTURE_BREAK_BEAR
            elif 'ORDER_BLOCK' in u_type.upper():
                etype = EventType.ORDER_BLOCK
            else: continue
            new_events.append(CourtEvent(event_type=etype, symbol="BTCUSDT", timestamp=dt, price=price, metadata={"source": "URANUS"}))
            
        # 🟢 C. MACD Signals
        macd_sigs = macd_engine.detect(df_context)
        if macd_sigs:
            for msig in macd_sigs:
                etype = EventType.MACD_DIVERGENCE if 'DIV' in msig.signal_type.value.upper() else EventType.MACD_BULLISH_CROSS
                new_events.append(CourtEvent(event_type=etype, symbol="BTCUSDT", timestamp=dt, price=price, metadata={"source": "MACD"}))

        # 🟢 D. SwingMACD V4 (The Brain)
        sm_results = swingmacd.calculate(df_context, output_format='dataclass')
        swings_dataclass = sm_results.get('swings', [])

        # --- معالجة الأحداث وأرشفة الذاكرة ---
        found_golden = False
        for evt in new_events:
            evt_key = ("BTCUSDT", "15m", evt.event_type.value, dt.isoformat())
            if evt_key not in sent_events_registry:
                # 🛡️ الخطوة الأهم: إضافة للطابور + أرشفة في المستودع
                trigger_queue.add_event(evt)
                warehouse.add_event(evt) 
                sent_events_registry.add(evt_key)
                found_golden = True
                
                chronicle(f"📢 [EVENT] {evt.event_type.value} detected @ {price:.2f} (Time: {dt})")
                chronicle(f"📥 [PERSISTENCE] Event archived in Warehouse. Store size: {len(warehouse.event_store)}")

        # --- تحديث وعي المحافظ (Governor Awareness) ---
        # محاكاة تحديث المحافظ كما في سكربت التصدير لضمان مزامنة حالة السوق
        governor.evaluate_market_consciousness({'instability': 0.1}, swings_dataclass if 'swings_dataclass' in locals() else [])
        
        # --- انعقاد المحكمة (Judicial Layer) ---
        # 🧪 [EXPERIMENT] Convene Court on EVERY candle to match Canvas Export behavior
        # هذا يضمن أن القاضي يراقب الاختراقات لحظياً ولا يفوت أي شمعة انفجارية
        chronicle(f"⚖️ [COURT_EXPERIMENT] Consulting Judge for Candle: {dt} | Gov: {governor.state.regime.name}")
        
        # التأكد من أن القاضي سيجد الأحداث في المستودع (إن وجدت)
        active_types = warehouse.types("BTCUSDT", timestamp=dt)
        prices = {"BTCUSDT": price}
        
        # استنباط سبب الاستدعاء (إما حدث حقيقي أو "سؤال دوري")
        trigger_reason = trigger_queue.get_trigger_reason(dt)
        
        verdict = await council.convene(prices, position=simulator.get_position("BTCUSDT"), trigger_reason=trigger_reason, governor_state=governor.state.regime.name)
        
        # استخراج التبرير من أصوات المجلس المخزنة
        justification = ""
        if council.last_votes:
            justification = council.last_votes[0].justification
            chronicle(f"👨‍⚖️ [JUDGE_REASON] {council.last_votes[0].judge_id}: {justification}")

        if verdict and verdict.decision.value in ["BUY", "SELL"]:
            # 🏛️ Financial Power Injection (Matching Canvas Export)
            equity = simulator.get_total_equity()
            leveraged_usdt = equity * 0.2 * 5.0
            qty = leveraged_usdt / price
            side = "LONG" if verdict.decision.value == "BUY" else "SHORT"
            
            chronicle(f"💰 [POWER_ENTRY] Verdict: {verdict.decision.value} | Qty: {qty:.4f} @ {price}")
            await simulator.create_order(symbol="BTCUSDT", side=side, type="MARKET", amount=qty)

        # تسجيل القرار للتتبع اللاحق
        active_trades.append({
            "time": dt,
            "price": price,
            "index": i + warmup_size,
            "verdict": verdict.decision.value if verdict else "WAIT",
            "reason": justification
        })
        
        trigger_queue.clear_queue(dt)
        chronicle(f"✅ [SESSION_END] Court adjourned at {dt}")
        chronicle("-" * 40)


        # --- تتبع نتائج القرارات السابقة (Outcome Tracking) ---
        for trade in active_trades[:]:
            # إذا مر 12 شمعة (3 ساعات) أو وصلنا لنهاية الملف
            if i >= trade['index'] + 12 or i == len(df_data) - 1:
                entry_price = trade['price']
                exit_price = price
                pnl_pct = ((exit_price - entry_price) / entry_price) * 100
                
                outcome = "neutral"
                if pnl_pct > 0.5: outcome = "PROFITABLE_LONG"
                elif pnl_pct < -0.5: outcome = "PROFITABLE_SHORT"
                
                decision = trade['verdict']
                chronicle(f"🔍 [OUTCOME] Trade from {trade['time']} evaluated at {dt}:")
                chronicle(f"   → Entry: {entry_price:.2f} | Exit: {exit_price:.2f} | PnL: {pnl_pct:.2f}%")
                chronicle(f"   → Verdict was: {decision} | Result: {outcome}")
                
                # التحقق من صحة القرار
                if decision == "BUY" and pnl_pct > 0: chronicle("   ✅ Correct Choice: BUY was profitable.")
                elif decision == "SELL" and pnl_pct < 0: chronicle("   ✅ Correct Choice: SELL was profitable.")
                elif decision == "WAIT" and abs(pnl_pct) < 0.2: chronicle("   ✅ Correct Choice: Market stayed flat.")
                elif decision == "WAIT" and abs(pnl_pct) > 0.5: chronicle("   ⚠️ Missed Opportunity: Market moved significantly.")
                
                active_trades.remove(trade)

        # تنظيف الذاكرة
        if len(sent_events_registry) > 100:
            sent_events_registry = set(list(sent_events_registry)[-50:])

    chronicle("🏁 Flashback Simulation Complete.")
    chronicle(f"📝 Full Report in {LOG_FILE}")

if __name__ == "__main__":
    asyncio.run(main_flashback())
