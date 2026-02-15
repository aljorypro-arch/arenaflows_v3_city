"""
⚡📈 الوميض المرتد السيادي - تصدير Canvas المستقل (Bull Run Canvas Export)
محرك تدقيق العهد الجديد لاختبار الأداء في ترند صاعد قوي.
المخرج: ملف HTML مستقل يعمل بدون سيرفر (Standalone Canvas Pro)
"""

import os
import sys
import asyncio
import time
import logging
from datetime import datetime, timedelta
import pandas as pd
import json
from tqdm import tqdm

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

import src.court2.config as court_config
import src.court2.mizan as mizan
# 🔥 Hard-Patch Council Config for Backtest
court_config.REQUIRED_JUDGES = set()
court_config.DEGRADED_POSITION_REDUCTION = 1.0
court_config.CONSENSUS_THRESHOLD = 0.01 # Allow any signal
mizan.CONSENSUS_THRESHOLD = 0.01 # Direct patch for local copy in mizan.py
mizan.ELITE_PERCENTILE = 1.0 # Use all (TheTrueValue is only one)

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus import MessageBus
from src.court2.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court2.data_warehouse import warehouse
from src.strategies.active.Judge_TheTrueValue import Judge_TheTrueValue
from src.strategies.active.Judge_Sovereign_V3_Fighter import Strategy_Judge_Sovereign_V3_Fighter
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign
from src.intelligence.cognition.archivist import CognitionArchivist

# Logging Setup
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "reign_flashback_bull_run_canvas_export.log")

# Clear old log file
if os.path.exists(log_file):
    try:
        os.remove(log_file)
    except:
        pass

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(log_file, mode='w', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("BullRun_Canvas_Export")
print(f"📝 Logging to: {log_file}")

# 🧹 SOVEREIGN ZERO-STATE PROTOCOL
def zero_state_reset(project_root):
    print("🧹 [ZERO-STATE] Purging old files...")
    
    # 1. Logs
    logs_to_clear = [
        os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log"),
        os.path.join(project_root, "logs", "flashback_cognition.log"),
        os.path.join(project_root, "logs", "flashback_trades.log"),
        os.path.join(project_root, "logs", "court.log")
    ]
    for l in logs_to_clear:
        if os.path.exists(l):
            try: os.remove(l); print(f"   - Removed {os.path.basename(l)}")
            except: pass

    # 2. Database
    db_path = os.path.join(project_root, "data", "court_flashback", "audit_bull_run_canvas.db")
    if os.path.exists(db_path):
        try: os.remove(db_path); print(f"   - Purged Database: {os.path.basename(db_path)}")
        except: pass
    
    # 3. Karma
    karma_path = os.path.join(project_root, "data", "karma_ledger_bull_run_canvas.json")
    if os.path.exists(karma_path):
        try: os.remove(karma_path); print(f"   - Reset Karma: {os.path.basename(karma_path)}")
        except: pass

async def generate_bull_run_canvas():
    print("\n" + "="*80)
    print("📈🚀 BULL RUN CANVAS EXPORT - STANDALONE HTML GENERATOR")
    print("="*80)

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # Safely Reset Everything
    zero_state_reset(project_root)
    
    bus = MessageBus()
    karma_path = os.path.join(project_root, "data", "karma_ledger_bull_run_canvas.json")
    karma = KarmaLedger(storage_path=karma_path)
    
    # 2. Judges Selection
    # نحن نستخدم القاضي Occurrence لهذا الباك تست
    from src.strategies.active.Strategy_Judge_Sovereign_V9_Fighter import Strategy_Judge_Sovereign_V9_Fighter

    # from src.strategies.active.Judge_Occurrence_V2 import Strategy_Judge_Occurrence_V2
    # from src.strategies.active.Judge_Occurrence_V3_Adaptive import Strategy_Judge_Occurrence_V3_Adaptive
    # from src.strategies.active.Judge3_Trend_Follower import Strategy_Judge3_Trend_Follower
    # from src.strategies.active.Judge1_Perfect_Entry import Strategy_Judge1_Perfect_Entry
    from src.strategies.active.Judge_hack_Judge import Strategy_Judge_hack_Judge
    from src.strategies.active.Judge_bandar import Strategy_Judge_bandar
    from src.strategies.active.Judge_V2_Simple import Strategy_Judge_V2_Simple
    # from src.strategies.active.Judge_Sovereign_V2_Fighter import Strategy_Judge_Sovereign_V2_Fighter

    # Instantiate the judge (as a Strategy/Agent)
    # Strategy_Judge_Occurrence inherits BaseAgent.
    # We need to bridge it to be used as a Judge in CouncilSession or just run it as an Agent.
    # The CouncilSession expects 'judges' list. 
    # Let's adapt it: The Flashback script expects an object with 'weight' and 'on_market_ohlcv_sync'.
    # BaseAgent has on_market_ohlcv but maybe not exactly what Council expects if it's V2.
    # However, Strategy_Judge_Occurrence is an ACTIVE STRATEGY (V8).
    # We should treat it as the "Sovereign" source of truth.
    
    judge_agent = Strategy_Judge_Sovereign_V9_Fighter("Judge_Fighter_V9", bus)
    await judge_agent.setup()
    judge_agent.weight = 100.0
    judges = [judge_agent]
    
    # Council & Infrastructure
    simulator = SovereignExchange("Simulator", bus, initial_balance=5000.0, silent_mode=True)
    await simulator.reset(initial_usdt=5000.0)
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=10.0)
    
    # Storage
    db_dir = os.path.join(project_root, "data", "court_flashback")
    os.makedirs(db_dir, exist_ok=True)
    recorder_path = os.path.join(db_dir, "audit_bull_run_canvas.db")
    if os.path.exists(recorder_path):
        try:
            os.remove(recorder_path)
            print(f"🧹 Cleared old Judicial DB: {recorder_path}")
        except Exception as e:
            print(f"⚠️ Could not clear DB: {e}")
            
    recorder = JudicialRecorderDB(db_path=recorder_path)
    council = CouncilSession(judges, None, karma, bus=bus, recorder=recorder)
    
    # --- 🧠 COGNITIVE LAYER ---
    cog_log_path = os.path.join(log_dir, "flashback_cognition.log")
    if os.path.exists(cog_log_path):
        os.remove(cog_log_path)
    
    archivist = CognitionArchivist(bus, log_path=cog_log_path)
    await archivist.start()
    print(f"🧠 Cognition Archivist activated. Traces -> {cog_log_path}")
    
    # 4. Data Loading
    symbol = "BTCUSDT"
    timeframe = "15m"
    
    print("🔄 Loading 15m data...")
    # data_path = os.path.join(project_root, "data", "parquet_db", "BTCUSDT_15m.parquet")
    data_path = os.path.join(project_root, "data", "flashback_data_15m.csv")
    
    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return

    df_raw = pd.read_csv(data_path)
    if 'timestamp' not in df_raw.columns and 'time' in df_raw.columns:
         df_raw['timestamp'] = pd.to_datetime(df_raw['time']).astype(int) // 10**6
    
    if 'timestamp' in df_raw.columns:
        # Force unit='ms' to avoid nanosecond confusion (Source of 1970 bug)
        df_raw['timestamp'] = pd.to_datetime(df_raw['timestamp'], unit='ms')
        df_raw.set_index('timestamp', inplace=True)
    
    data_df = df_raw.copy()
    
    # 🎯 Sovereign Core: Warmup size MUST match strategy requirement
    total_len = len(data_df)
    warmup_size = 200
    start_idx = warmup_size
    end_idx = total_len - 1
    
    start_ts = data_df.index[start_idx]
    end_ts = data_df.index[end_idx]
    
    # Pre-warm data (Historical memory for judges)
    warmup_df = data_df.iloc[:start_idx].tail(warmup_size)
    # Focus data (The simulation period)
    simulation_df = data_df.iloc[start_idx:end_idx+1]
    # Chart data (Full range: Warmup + Simulation)
    chart_df = data_df.iloc[:end_idx+1]
    
    print(f"🔹 Bull Run Period: {start_ts} to {end_ts}")
    print(f"📊 Analyzing {len(simulation_df)} candles for the story ({len(chart_df)} on chart).")

    # Visual Tracking
    trade_events = []
    judgment_history = []
    equity_history = [] 
    trades_ledger = []  
    equity_history = [] 
    trades_ledger = []  
    backtest_now_ms = 0 # Track current simulation time
    
    def resolve_ts(ts_raw):
        if not ts_raw: return int(time.time() * 1000)
        try:
            # If it's already a large number (ms), return as is
            if str(ts_raw).isdigit() and int(ts_raw) > 1e11:
                return int(ts_raw)
            # If it's a small number (seconds), convert to ms
            if str(ts_raw).isdigit() and int(ts_raw) > 1e8:
                return int(float(ts_raw) * 1000)
            
            dt = pd.to_datetime(ts_raw)
            return int(dt.timestamp() * 1000)
        except:
            return int(time.time() * 1000)

    async def on_trade_event(event):
        nonlocal backtest_now_ms
        p = event.payload
        if p.get("status") in ["FILLED", "PARTIALLY_FILLED"]:
            # Prioritize provided timestamp (if any), otherwise use backtest clock
            ts_raw = p.get("timestamp") or p.get("time")
            if ts_raw:
                try:
                    ts_ms = int(pd.to_datetime(ts_raw).timestamp() * 1000)
                except:
                    ts_ms = backtest_now_ms
            else:
                ts_ms = backtest_now_ms
            
            # Avoid duplicate markers at the exact same millisecond
            if not any(t['timestamp'] == ts_ms and t['action'] == p.get("side") for t in trade_events):
                trade_events.append({
                    "timestamp": ts_ms,
                    "action": p.get("side"),
                    "price": float(p.get("price", 0.0)),
                    "size": float(p.get("amount", 0.0))
                })
                print(f"📝 Trade Recorded: {p.get('side')} {p.get('amount', 0.0)} @ {p.get('price', 0.0)} (TS: {ts_ms})")

    async def sovereign_trigger(payload):
        nonlocal backtest_now_ms
        ts_raw = payload.get("timestamp") or payload.get("time")
        symbol = payload.get("symbol")
        price = payload.get("close")
        
        # Consistent TS resolving
        ts_ms = resolve_ts(ts_raw)
        backtest_now_ms = ts_ms # Sync our global backtest clock
        
        warehouse.update_candle(payload)
        
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_Bull")
        
        # Activate SL/TP
        await simulator.on_ohlcv_update(event)
        
        # Update all judges
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)
        
        # FIX: Get real position for the council
        current_pos = simulator.get_position(symbol)
        v2_pos = {
            "side": current_pos.get("side", "NONE"),
            "amount": current_pos.get("amount", 0.0),
            "entry_price": current_pos.get("entry_price", 0.0)
        } if current_pos else {"side": "NONE", "amount": 0.0, "entry_price": 0.0}

        await council.convene({symbol: price}, position=v2_pos)
        
        # 📈 Record Equity for MDD
        equity_history.append(simulator.get_total_equity())
        
        # Record for Chart
        votes_count = len(council.last_votes) if hasattr(council, 'last_votes') else -1
        if votes_count > 0:
            from src.court2.mizan import decide
            direction, confidence, sc = decide(council.last_votes)
            
            # Update simulator price so Market Orders work
            simulator.current_prices[symbol] = price
            
            # 🛡️ Track Mother Range for Visualization
            v9_vars = getattr(judge_agent, 'vars', {})
            m_range = v9_vars.get("mother_range")
            current_intent = v9_vars.get("last_wave_event", "SCANNING")
            internal_class = direction if direction else "SCANNING"
            
            # 🔱 Visual Marker: Top Hunt
            is_top_hunt = (current_intent == "Wave 5 Complete")
            is_bottom_hunt = (current_intent == "Wave C Complete")

            # Record judgment for report
            judgment_history.append({
                "timestamp": ts_ms,
                "price": price,
                "direction": direction,
                "confidence": confidence * 100,
                "internal_classification": internal_class,
                "mother_range": m_range,
                "intent": current_intent,
                "is_top_hunt": is_top_hunt,
                "is_bottom_hunt": is_bottom_hunt,
                "votes": [{"judge": v.judge_id, "direction": v.decision, "confidence": v.confidence * 100, "reason": v.justification} for v in council.last_votes]
            })

            if direction in ["BUY", "SELL"] and confidence >= 0.01:
                # 🛡️ POSITION GUARD: Prevent opening multiple positions in the same direction
                current_side = v2_pos.get('side', 'NONE')
                if (direction == "BUY" and current_side == "LONG") or \
                   (direction == "SELL" and current_side == "SHORT"):
                    return

                # Calculate Qty: 20% of capital with 5x leverage
                equity = simulator.get_total_equity()
                leveraged_usdt = equity * 0.2 * 5.0
                qty = leveraged_usdt / price
                
                print(f"   [COUNCIL] Verdict: {direction} | Qty: {qty:.4f} @ {price}")

                # Direct synchronous execution to avoid Race Conditions (Prevents Liquidation Loop)
                await simulator.create_order(
                    symbol=symbol,
                    side="LONG" if direction == "BUY" else "SHORT",
                    type="MARKET",
                    amount=qty
                )
                
                # Manual record is now strictly fallback or redundant, let's keep it but ensure uniqueness
                # if not any(t['timestamp'] == ts_ms for t in trade_events):
                #      trade_events.append({
                #         "timestamp": ts_ms,
                #         "action": "BUY" if direction == "BUY" else "SELL",
                #         "price": price,
                #         "size": qty
                #     })

    bus.subscribe("trade.order_status", on_trade_event)

    # 🧬 Warming up Warehouse
    print(f"🧬 Warming up Warehouse with {len(warmup_df)} prior candles...")
    for ts, row in warmup_df.iterrows():
        payload = {
            "symbol": symbol, "timeframe": timeframe, "timestamp": ts.isoformat(),
            "open": row['open'], "high": row['high'], "low": row['low'], 
            "close": row['close'], "volume": row['volume']
        }
        warehouse.update_candle(payload)
        
        # لضمان امتلاء ذاكرة القضاة ببيانات الإحماء
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Warmup")
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)

    print(f"\n🚀 BULL RUN ENGAGE:")
    tasks = [asyncio.create_task(bus.start()), asyncio.create_task(simulator.run())]
    for j in judges:
        if hasattr(j, 'run'): tasks.append(asyncio.create_task(j.run()))

    # Process focus data
    for ts, row in tqdm(simulation_df.iterrows(), total=len(simulation_df)):
        payload = {
            "symbol": symbol, "timeframe": timeframe, "timestamp": ts.isoformat(),
            "open": row['open'], "high": row['high'], "low": row['low'], 
            "close": row['close'], "volume": row['volume']
        }
        await sovereign_trigger(payload)

    print("\n✅ SIMULATION COMPLETE. GENERATING STANDALONE HTML...")
    
    # 7. PREPARE DATA FOR EXPORT
    # Convert chart_df (Warmup + Simulation) to KLineCharts format
    candle_data = []
    for ts, row in chart_df.iterrows():
        # Force ms precision to avoid 1970 date error
        ms_ts = int(ts.value // 10**6) 
        candle_data.append({
            "timestamp": ms_ts,
            "open": float(row['open']),
            "high": float(row['high']),
            "low": float(row['low']),
            "close": float(row['close']),
            "volume": float(row['volume']),
            "turnover": float(row['close'] * row['volume'])
        })
    
    # Calculate final metrics
    final_bal = simulator.balances.get('USDT', 5000.0)
    total_equity = simulator.get_total_equity()
    pnl = total_equity - 5000.0
    pnl_pct = (pnl / 5000.0) * 100
    
    # 📉 CALCULATE MAXIMUM DRAWDOWN (MDD)
    mdd = 0.0
    if equity_history:
        peak = equity_history[0]
        for e in equity_history:
            if e > peak: peak = e
            dd = (peak - e) / peak * 100
            if dd > mdd: mdd = dd
    
    # 💾 SAVE TRADE LEDGER
    ledger_path = os.path.join(project_root, "logs", "flashback_trades.log")
    with open(ledger_path, 'w', encoding='utf-8') as f:
        for entry in trade_events:
            f.write(json.dumps(entry) + "\n")
    print(f"📝 Trade Ledger saved to: {ledger_path}")
    
    # 7.5 CALCULATE SOVEREIGN WAVES for export
    print("🧬 Calculating Sovereign Waves for export...")
    engine = SwingMACD_Sovereign()
    results = engine.calculate(chart_df, include_waves=True, output_format='dataclass')
    
    def add_truth_layer(swings_df: pd.DataFrame):
        swings_df = swings_df.copy()
        if len(swings_df) < 2: return swings_df
        # طول كل موجة
        swings_df["wave_length"] = swings_df["price"].diff().abs()
        # نسبة التغير مقارنة بالموجة السابقة
        swings_df["wave_decay"] = swings_df["wave_length"] / swings_df["wave_length"].shift(1)
        # تقلص موجتين متتاليتين
        swings_df["compression"] = (
            (swings_df["wave_decay"] < 1) &
            (swings_df["wave_decay"].shift(1) < 1)
        )
        return swings_df

    # Extract Swings for Truth Layer Analysis
    sw_list = []
    for r in results['candles']:
        if r.get('swing_type'):
            sw_list.append({
                "timestamp": r.get('timestamp'),
                "price": float(r.get('price_at_swing')),
                "type": "HIGH" if r.get('swing_type') == "High Swing" else "LOW"
            })
    
    swings_df = pd.DataFrame(sw_list)
    if not swings_df.empty:
        swings_df = add_truth_layer(swings_df)
        
        def add_range_break_validator(swings_df: pd.DataFrame):
            swings_df = swings_df.copy()
            swings_df["breakout_valid"] = False
            for i in range(3, len(swings_df)):
                # آخر ثلاث موجات قبل الحالية
                last_wave = swings_df.iloc[i]
                prev_wave = swings_df.iloc[i - 1]
                prev2_wave = swings_df.iloc[i - 2]
                # تحقق من وجود Compression سابق
                compression_active = prev_wave.get("compression", False)
                # طول الموجة الجديدة
                new_length = abs(last_wave["price"] - prev_wave["price"])
                # أطول موجتين داخل الرينج
                range_max = max(
                    abs(prev_wave["price"] - prev2_wave["price"]),
                    abs(prev2_wave["price"] - swings_df.iloc[i - 3]["price"])
                )
                # شرط الكسر الحقيقي
                if compression_active and new_length > range_max:
                    swings_df.at[swings_df.index[i], "breakout_valid"] = True
            return swings_df

        def add_range_box(swings_df: pd.DataFrame):
            swings_df = swings_df.copy()
            swings_df["range_high"] = None
            swings_df["range_low"] = None
            active_range_high = None
            active_range_low = None
            for i in range(3, len(swings_df)):
                # إذا تم اكتشاف Compression
                if swings_df.iloc[i].get("compression"):
                    recent_prices = swings_df.iloc[i-2:i+1]["price"]
                    active_range_high = recent_prices.max()
                    active_range_low = recent_prices.min()
                # إذا تحقق كسر حقيقي → إلغاء الرينج
                if swings_df.iloc[i].get("breakout_valid", False):
                    active_range_high = None
                    active_range_low = None
                swings_df.at[swings_df.index[i], "range_high"] = active_range_high
                swings_df.at[swings_df.index[i], "range_low"] = active_range_low
            return swings_df

        swings_df = add_range_break_validator(swings_df)
        swings_df = add_range_box(swings_df)
        
        if swings_df.iloc[-1]["compression"]:
            print("⚠️ [STRICT AUDIT] TRUE_COMPRESSION detected - السوق يختنق")
            
        if swings_df.iloc[-1]["breakout_valid"]:
            print("🚀 [STRICT AUDIT] VALID RANGE BREAK DETECTED - Expansion confirmed.")

    swings_data = []
    for i, r in enumerate(results['candles']):
        if r.get('swing_type'):
            sw_type = r.get('swing_type')
            ts_obj = pd.to_datetime(r.get('timestamp'))
            ms_ts = int(ts_obj.value // 10**6)
            
            sw_item = {
                "timestamp": ms_ts,
                "price": float(r.get('price_at_swing')),
                "type": "HIGH" if sw_type == "High Swing" else "LOW",
                "label": "H" if sw_type == "High Swing" else "L",
                "color": "#ff3131" if sw_type == "High Swing" else "#39ff14"
            }
            
            # Add Truth Toggles if found in swings_df
            if not swings_df.empty:
                # Find matching row in swings_df by price/type/timestamp effectively
                match = swings_df[swings_df['timestamp'] == r.get('timestamp')]
                if not match.empty:
                    row = match.iloc[0]
                    if row.get("compression"): sw_item["label"] += " (C)"
                    if row.get("breakout_valid"): 
                        sw_item["label"] = "Expansion"
                        sw_item["color"] = "#00ffff" # Cyan for Expansion

            swings_data.append(sw_item)
            
    # 🏛️ MOTHER RANGE VISUALIZATION
    range_boxes = []
    current_box = None
    
    for entry in judgment_history:
        m_range = entry.get("mother_range")
        if m_range and not current_box:
            # Start a new range box
            # Resolve start_ts from index if possible
            try:
                actual_start_ts = int(chart_df.index[m_range['anchor_index']].value // 10**6)
            except:
                actual_start_ts = entry["timestamp"]

            current_box = {
                "start_ts": actual_start_ts,
                "high": m_range['high'],
                "low": m_range['low'],
                "color": "rgba(255, 255, 255, 0.1)"
            }
            
        elif not m_range and current_box:
            # Range ended (Breakout or Peak)
            # Extend 50 candles into the future as requested
            future_extension = 50 * 15 * 60 * 1000 # 50 * 15m in ms
            current_box["end_ts"] = entry["timestamp"] + future_extension
            range_boxes.append(current_box)
            current_box = None
            
        # 🚀 LABEL: break_Rung
        if entry.get("internal_classification") == "MOTHER_RANGE_BREAKOUT":
            swings_data.append({
                "timestamp": entry["timestamp"],
                "price": entry["price"],
                "type": "BREAKOUT",
                "label": "break_Rung",
                "color": "#ff3131"
            })
            
    # If range is still active at the end, extend it
    if current_box:
        current_box["end_ts"] = candle_data[-1]["timestamp"] + (50 * 15 * 60 * 1000) # +50 candles
        range_boxes.append(current_box)
    sim_start_ms = int(start_ts.value // 10**6)
    sim_start_price = chart_df.loc[start_ts, 'low'] * 0.9998
    swings_data.append({
        "timestamp": sim_start_ms,
        "price": sim_start_price,
        "type": "SIM_START",
        "label": "🚀 SIM START",
        "color": "#007bff" # Blue like the user requested
    })

    # Add special labels for Shallow Corrections (P1-P4)
    if results.get('waves'):
        for wave in results['waves']:
            if wave.wave_type == 'CORRECTION' and hasattr(wave, 'is_shallow') and wave.is_shallow:
                wave_idx = results['waves'].index(wave)
                if wave_idx > 0:
                    prev_wave = results['waves'][wave_idx - 1]
                    # P1: Start of Impulse
                    swings_data.append({
                        "timestamp": int(pd.to_datetime(prev_wave.start_time).value // 10**6),
                        "price": float(prev_wave.price_start),
                        "type": "STRUCTURAL", "label": "P1", "color": "#ffffff" # White
                    })
                    # P2: Peak of Impulse (Start of Correction)
                    swings_data.append({
                        "timestamp": int(pd.to_datetime(prev_wave.end_time).value // 10**6),
                        "price": float(prev_wave.price_peak),
                        "type": "STRUCTURAL", "label": "P2", "color": "#ffffff"
                    })
                    # P3: Peak of Correction
                    swings_data.append({
                        "timestamp": int(pd.to_datetime(wave.end_time).value // 10**6),
                        "price": float(wave.price_peak),
                        "type": "STRUCTURAL", "label": "P3", "color": "#ffffff"
                    })
                    # P4: End of Correction (Current)
                    swings_data.append({
                        "timestamp": int(pd.to_datetime(wave.end_time).value // 10**6),
                        "price": float(wave.price_peak) * 1.0005, # Offset slightly
                        "type": "STRUCTURAL", "label": "P4", "color": "#ffffff"
                    })
                    # The "1/3" label is already there or we can refine it
                    swings_data.append({
                        "timestamp": int(pd.to_datetime(wave.end_time).value // 10**6),
                        "price": float(wave.price_peak) * 0.9995,
                        "type": "SHALLOW", "label": "1/3", "color": "#00ffff"
                    })

    # Prepare Correct Trade Events for Overlays
    mapped_trades = []
    for t in trade_events:
        action = "BUY" if t['action'] == "LONG" else ("SELL" if t['action'] == "SHORT" else "EXIT")
        mapped_trades.append({
            "timestamp": t['timestamp'],
            "price": float(t['price']),
            "action": action
        })

    # 8. READ CANVAS TEMPLATE
    template_path = os.path.join(os.path.dirname(__file__), "..", "src", "web", "templates", "canvas_pro.html")
    with open(template_path, 'r', encoding='utf-8') as f:
        html_template = f.read()
    
    # 9. CREATE STANDALONE DATAFEED
    standalone_datafeed = """
        // 🔒 STANDALONE DATA - INJECTED BY SOVEREIGN EXPORT ENGINE
        window.SOVEREIGN_CANDLE_DATA = {CANDLE_DATA};
        window.SOVEREIGN_TRADE_EVENTS = {TRADE_EVENTS};
        window.SOVEREIGN_SWINGS_DATA = {SWINGS_DATA};
        window.SOVEREIGN_JUDGMENTS = {JUDGMENTS};
        window.SOVEREIGN_METRICS = {METRICS};
        window.SOVEREIGN_RANGE_BOXES = {RANGE_BOXES};
        
        // --- OVERRIDE SYSTEM FUNCTIONS (v10 STANDALONE FIX) ---
        window.updateHUD = function() {
            const m = SOVEREIGN_METRICS;
            document.getElementById('hud-balance').innerText = '$' + m.final_balance.toLocaleString();
            document.getElementById('hud-price').innerText = 'SOVEREIGN V9: MOTHER RANGE PROTOCOL';
            document.getElementById('hud-status').innerText = 'PnL: ' + (m.pnl >= 0 ? '+' : '') + '$' + m.pnl.toFixed(2) + ' (' + m.pnl_pct.toFixed(2) + '%)';
            document.getElementById('hud-status').style.color = m.pnl >= 0 ? '#39ff14' : '#ff3131';
        };

        window.injectSovereignWaves = function() {
            const chart = sovereignInternalChart;
            if (!chart || !SOVEREIGN_SWINGS_DATA.length) return;
            const points = SOVEREIGN_SWINGS_DATA.map(s => ({ timestamp: s.timestamp, value: s.price }));
            chart.createOverlay({
                name: 'sovereignWaves',
                id: 'sovereign_zigzag_main',
                points: points,
                extendData: SOVEREIGN_SWINGS_DATA,
                visible: true,
                zLevel: 999
            });
            
            // 🟦 INJECT RANGE BOXES
            if (window.SOVEREIGN_RANGE_BOXES) {
                window.SOVEREIGN_RANGE_BOXES.forEach((box, index) => {
                    chart.createOverlay({
                        name: 'rect',
                        extendData: 'Mother Range',
                        points: [
                            { timestamp: box.start_ts, value: box.high },
                            { timestamp: box.end_ts, value: box.low }
                        ],
                        styles: { rect: { fillColor: 'rgba(255, 255, 255, 0.05)', strokeColor: 'rgba(255, 255, 255, 0.4)', strokeWidth: 1 } }
                    });
                });
            }
        };

        window.injectSovereignDecisions = function() {
            const chart = sovereignInternalChart;
            if (!chart || !SOVEREIGN_TRADE_EVENTS.length) return;
            
            // 🎨 SOVEREIGN OVERRIDE: Enhance Label Visibility
            klinecharts.registerOverlay({
                name: 'sovereignDecisions',
                needDefaultPointFigure: false,
                needDefaultXAxisFigure: false,
                needDefaultYAxisFigure: false,
                createPointFigures: ({ overlay, coordinates }) => {
                    const figures = [];
                    const decisions = overlay.extendData || [];
                    if (coordinates.length === 0) return [];
                    for (let i = 0; i < coordinates.length; i++) {
                        const d = decisions[i] || {};
                        const coord = coordinates[i];
                        const isBuy = d.action === 'BUY';
                        const isSell = d.action === 'SELL';
                        const color = isBuy ? '#39ff14' : (isSell ? '#ff3131' : '#ffea00');
                        const label = isBuy ? 'LONG' : (isSell ? 'SHORT' : 'EXIT');

                        // 1. Symbol Maker
                        if (isBuy) {
                            figures.push({ type: 'polygon', attrs: { coordinates: [{ x: coord.x, y: coord.y - 12 }, { x: coord.x - 10, y: coord.y + 12 }, { x: coord.x + 10, y: coord.y + 12 }] }, styles: { style: 'fill', color: color } });
                        } else if (isSell) {
                            figures.push({ type: 'polygon', attrs: { coordinates: [{ x: coord.x, y: coord.y + 12 }, { x: coord.x - 10, y: coord.y - 12 }, { x: coord.x + 10, y: coord.y - 12 }] }, styles: { style: 'fill', color: color } });
                        } else {
                            figures.push({ type: 'circle', attrs: { x: coord.x, y: coord.y, r: 10 }, styles: { style: 'fill', color: color } });
                        }

                        // 2. BIG BOLD LABEL
                        figures.push({
                            type: 'text',
                            attrs: {
                                x: coord.x,
                                y: isBuy ? coord.y + 30 : (isSell ? coord.y - 45 : coord.y - 35),
                                text: label,
                                align: 'center',
                                baseline: 'middle'
                            },
                            styles: { 
                                color: color, // Use decision color
                                size: 24,    // MUCH BIGGER
                                family: 'Outfit',
                                weight: '900' // Extra Bold
                            }
                        });
                    }
                    return figures;
                }
            });

            const points = SOVEREIGN_TRADE_EVENTS.map(t => ({
                timestamp: t.timestamp,
                value: t.price
            }));

            chart.createOverlay({
                name: 'sovereignDecisions',
                id: 'sovereign_trades_main',
                points: points,
                extendData: SOVEREIGN_TRADE_EVENTS,
                visible: true,
                zLevel: 1000
            });
        };
        
        function changeSovereignSymbol(symbol) {
            console.log('[STANDALONE] Symbol change disabled');
        }
    """
    # Replace placeholders with real JSON
    standalone_datafeed = standalone_datafeed.replace("{CANDLE_DATA}", json.dumps(candle_data))
    standalone_datafeed = standalone_datafeed.replace("{TRADE_EVENTS}", json.dumps(mapped_trades))
    standalone_datafeed = standalone_datafeed.replace("{SWINGS_DATA}", json.dumps(swings_data))
    standalone_datafeed = standalone_datafeed.replace("{JUDGMENTS}", json.dumps(judgment_history))
    standalone_datafeed = standalone_datafeed.replace("{RANGE_BOXES}", json.dumps(range_boxes))
    standalone_datafeed = standalone_datafeed.replace("{METRICS}", json.dumps({
        "initial_balance": 5000.0,
        "final_balance": final_bal,
        "total_equity": total_equity,
        "pnl": pnl,
        "pnl_pct": pnl_pct,
        "mdd": mdd,
        "trades_count": len(trade_events)
    }))
    
    # 10. INJECT DATA INTO TEMPLATE
    # Simply inject the standalone script at the beginning of the script tag
    html_standalone = html_template.replace("<script>", f"<script>\n{standalone_datafeed}\n")
    
    # Update title
    html_standalone = html_standalone.replace(
        "Sovereign Canvas Pro | كانفاس السيادة المحترف",
        f"Bull Run Audit {start_ts.strftime('%Y-%m-%d')} | Sovereign Canvas Export"
    )
    
    # Remove Heartbeat (periodic updates) to prevent chart duplication
    # Find and remove the setInterval for waves/decisions refresh
    heartbeat_start = "// Sovereign Heartbeat: Periodic Wave Update (every 30s)"
    heartbeat_end = "}, 30000);"
    if heartbeat_start in html_standalone:
        start_idx = html_standalone.find(heartbeat_start)
        end_idx = html_standalone.find(heartbeat_end, start_idx)
        if end_idx != -1:
            # Remove the entire heartbeat block
            html_standalone = html_standalone[:start_idx] + html_standalone[end_idx + len(heartbeat_end):]
            print("✅ Removed Heartbeat to prevent chart duplication")
    
    # ❌ Disable conflicting original functions that try to fetch from API
    html_standalone = html_standalone.replace("async function injectSovereignWaves()", "async function _disabled_injectSovereignWaves()")
    html_standalone = html_standalone.replace("async function injectSovereignDecisions()", "async function _disabled_injectSovereignDecisions()")
    html_standalone = html_standalone.replace("async function updateHUD()", "async function _disabled_updateHUD()")
    
    # Also remove the initial delayed injection (we'll inject once on load)
    delayed_injection = "// Inject waves after a short delay"
    if delayed_injection in html_standalone:
        start_idx = html_standalone.find(delayed_injection)
        end_idx = html_standalone.find("}, 3000);", start_idx)
        if end_idx != -1:
            # Replace with immediate injection
            html_standalone = html_standalone[:start_idx] + \
                "// Inject data immediately on load\n                injectSovereignWaves();\n                injectSovereignDecisions();\n" + \
                html_standalone[end_idx + len("}, 3000);"):]
            print("✅ Changed delayed injection to immediate injection")
    
    # 🩹 FIX: Inject Time Format for X-Axis (User Reported Issue)
    # Ensure candles show Date + Time (HH:mm) instead of just Date
    chart_init_line = "const chart = klinecharts.init('chart-container');"
    chart_style_fix = """
            const chart = klinecharts.init('chart-container');
            // 🕒 FIX: Force X-Axis to show Date + Time
            chart.setStyles({
                xAxis: {
                    tickText: {
                        color: '#7d8590',
                        size: 10,
                        family: 'Outfit',
                        paddingTop: 5,
                        paddingBottom: 5,
                        // Custom formatter for timestamp
                        format: (timestamp) => {
                             const d = new Date(timestamp);
                             return `${d.getMonth()+1}/${d.getDate()} ${d.getHours().toString().padStart(2,'0')}:${d.getMinutes().toString().padStart(2,'0')}`;
                        }
                    }
                },
                // Dark Mode Grid
                grid: {
                    horizontal: { show: true, color: '#1a1d23' },
                    vertical: { show: true, color: '#1a1d23' }
                }
            });
    """
    if chart_init_line in html_standalone:
        html_standalone = html_standalone.replace(chart_init_line, chart_style_fix)
        print("✅ Injected X-Axis Time Format Fix")
    
    # 11. SAVE STANDALONE HTML
    reports_dir = os.path.join(project_root, "reports", "flashback")
    os.makedirs(reports_dir, exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = os.path.join(reports_dir, f"bull_run_canvas_{ts}.html")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_standalone)
    
    print(f"\n📈 Standalone Canvas Ready: {os.path.abspath(output_path)}")
    print(f"💰 Final Metrics:")
    print(f"   Initial Balance: $5,000.00")
    print(f"   Final Equity: ${total_equity:.2f}")
    print(f"   PnL: ${pnl:+.2f} ({pnl_pct:+.2f}%)")
    print(f"   Max Drawdown: {mdd:.2f}%")
    print(f"   Trades Executed: {len(trade_events)}")
    
    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    try:
        asyncio.run(generate_bull_run_canvas())
    except Exception as e:
        import traceback
        print("\n🔪 SYSTEM KNIVES DETECTED ERROR 🔪")
        print("="*60)
        traceback.print_exc()
        print("="*60)
        sys.exit(1)
