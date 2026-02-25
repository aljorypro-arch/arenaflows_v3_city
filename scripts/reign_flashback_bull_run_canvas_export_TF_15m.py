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
from src.strategies.active.Judge_Investigator import Judge_Investigator
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.intelligence.cognition.archivist import CognitionArchivist
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary, MarketStructureEvent
from src.governor.sovereign_governor import SovereignGovernor
from src.intelligence.reinforcement.reinforcement_layer import ReinforcementLayer

# Logging Setup
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "reign_flashback_bull_run_canvas_export_TF_15m.log")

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
logger = logging.getLogger("BullRun_Canvas_Export_TF_15m")
print(f"📝 Logging to: {log_file}")

# 🧹 SOVEREIGN ZERO-STATE PROTOCOL
def zero_state_reset(project_root):
    print("🧹 [ZERO-STATE] Purging old files...")
    
    # 1. Logs
    logs_to_clear = [
        os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export_TF_15m.log"),
        os.path.join(project_root, "logs", "flashback_cognition_TF_15m.log"),
        os.path.join(project_root, "logs", "flashback_trades_TF_15m.log"),
        os.path.join(project_root, "logs", "flashback_swingmacd_TF_15m.log"),
        os.path.join(project_root, "logs", "court_TF_15m.log")
    ]
    for l in logs_to_clear:
        if os.path.exists(l):
            try: os.remove(l); print(f"   - Removed {os.path.basename(l)}")
            except: pass

    # 2. Database
    db_path = os.path.join(project_root, "data", "court_flashback", "audit_bull_run_canvas_TF_15m.db")
    if os.path.exists(db_path):
        try: os.remove(db_path); print(f"   - Purged Database: {os.path.basename(db_path)}")
        except: pass
    
    # 3. Karma — ⚠️ SOVEREIGN LEARNING: لا حذف للكارما — التعلم يتراكم عبر الجلسات
    karma_path = os.path.join(project_root, "data", "karma_ledger_bull_run_canvas_TF_15m.json")
    if os.path.exists(karma_path):
        print(f"   📚 [LEARNING] KarmaLedger preserved — loading previous judge weights...")
    else:
        print(f"   🆕 [LEARNING] First session — KarmaLedger will be created fresh.")

async def generate_bull_run_canvas():
    print("\n" + "="*80)
    print("📈🚀 BULL RUN CANVAS EXPORT - STANDALONE HTML GENERATOR")
    print("="*80)

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # Safely Reset Everything
    zero_state_reset(project_root)
    
    bus = MessageBus()
    karma_path = os.path.join(project_root, "data", "karma_ledger_bull_run_canvas_TF_15m.json")
    karma = KarmaLedger(storage_path=karma_path)
    
    # 2. Judges Selection
    # نحن نستخدم القاضي V4 Supreme لهذا الباك تست
    from src.strategies.active.Judge_Sovereign_V4_Supreme import Strategy_Judge_Sovereign_V4_Supreme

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
    # V3 Fighter uses Sovereign V3 Engine (Al-Wetra)
    
    from src.strategies.active.Judge_Sovereign_V4_Supreme import Strategy_Judge_Sovereign_V4_Supreme
    
    # 🏛️ The Primary Judge (Technical Excellence)
    judge_agent = Strategy_Judge_Sovereign_V4_Supreme("Judge_Sovereign_V4_Supreme", bus)
    await judge_agent.setup()
    judge_agent.weight = 100.0
    
    judges = [judge_agent]
    
    # Council & Infrastructure
    # Council & Infrastructure
    # CRITICAL FIX: silent_mode=False is REQUIRED for DB query to work!
    # And we must use an ISOLATED DB path to avoid corrupting live data.
    db_dir = os.path.join(project_root, "data", "court_flashback")
    os.makedirs(db_dir, exist_ok=True)
    
    simulator_db_path = os.path.join(db_dir, "simulator_flashback_TF_15m.db")
    if os.path.exists(simulator_db_path):
        try: os.remove(simulator_db_path)
        except: pass
        
    simulator = SovereignExchange("Simulator", bus, initial_balance=5000.0, silent_mode=False) # Silent=False enables DB
    simulator.db_path = simulator_db_path # Override DB path
    simulator._init_db() # Explicitly initialize the new DB file (Create Tables)
    await simulator.reset(initial_usdt=5000.0)
    
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=10.0)
    os.makedirs(db_dir, exist_ok=True)
    recorder_path = os.path.join(db_dir, "audit_bull_run_canvas_TF_15m.db")
    if os.path.exists(recorder_path):
        try:
            os.remove(recorder_path)
            print(f"🧹 Cleared old Judicial DB: {recorder_path}")
        except Exception as e:
            print(f"⚠️ Could not clear DB: {e}")
            
    recorder = JudicialRecorderDB(db_path=recorder_path)
    council = CouncilSession(judges, None, karma, bus=bus, recorder=recorder)
    
    # --- 🧠 COGNITIVE LAYER ---
    cog_log_path = os.path.join(log_dir, "flashback_cognition_TF_15m.log")
    if os.path.exists(cog_log_path):
        os.remove(cog_log_path)
    
    archivist = CognitionArchivist(bus, log_path=cog_log_path)
    await archivist.start()
    print(f"🧠 Cognition Archivist activated. Traces -> {cog_log_path}")

    # --- 🛡️ GUARDIAN PROTECTION LAYER ---
    uranus = UranusLibrary()
    print("🛡️ Guardian Structural Monitor (Uranus) initialized.")
    
    # 4. Data Loading
    symbol = "BTCUSDT"
    timeframe = "15m"
    
    print("🔄 Loading 15m data...")
    # ✅ استخدام نفس مصدر بيانات السكريبت القديم الناجح (1000+ شمعة)
    data_path = os.path.join(project_root, "data", "flashback_data_today_15m.csv")

    if not os.path.exists(data_path):
        # fallback للـ parquet إذا لم يوجد CSV
        data_path = os.path.join(project_root, "data", "parquet_db", "BTCUSDT_15m.parquet")
        print(f"⚠️ CSV not found, falling back to parquet: {data_path}")

    print(f"🔄 Loading {timeframe} data from: {os.path.basename(data_path)}")

    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return

    if data_path.endswith('.csv'):
        data_df = pd.read_csv(data_path)
        if 'timestamp' not in data_df.columns and 'time' in data_df.columns:
            data_df['timestamp'] = pd.to_datetime(data_df['time']).astype(int) // 10**6
        if 'timestamp' in data_df.columns:
            data_df['timestamp'] = pd.to_datetime(data_df['timestamp'], unit='ms')
            data_df.set_index('timestamp', inplace=True)
    else:
        data_df = pd.read_parquet(data_path)
        if 'timestamp' in data_df.columns:
            data_df['timestamp'] = pd.to_datetime(data_df['timestamp'])
            data_df.set_index('timestamp', inplace=True)

    data_df.sort_index(inplace=True)
    
    # 🎯 Sovereign Core: Warmup size — ديناميكي يتكيف مع حجم البيانات
    total_len = len(data_df)
    warmup_size = min(200, int(total_len * 0.10))  # لا يتجاوز 10% من البيانات
    warmup_size = max(50, warmup_size)              # حد أدنى 50 شمعة
    logger.info(f"📊 Total Candles: {total_len} | Warmup: {warmup_size}")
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

    # 🏛️ INITIALIZE SOVEREIGN GOVERNOR (with Persistent Memory)
    logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    trades_log = os.path.join(logs_dir, "flashback_trades_TF_15m.log")
    cognition_log = os.path.join(logs_dir, "flashback_cognition_TF_15m.log")
    gov_state_path = os.path.join(project_root, "data", "governor_permanent_state.json")
    gov_memory_path = os.path.join(project_root, "data", "sovereign_memory.json")
    governor = SovereignGovernor(
        trades_log,
        cognition_log,
        state_path=gov_state_path,
        memory_path=gov_memory_path,
    )

    # 🎯 INITIALIZE REINFORCEMENT LAYER
    patterns_path = os.path.join(project_root, "data", "golden_patterns.json")
    active_judge_ids = [j.__class__.__name__ for j in judges]
    reinforcement = ReinforcementLayer(
        karma_ledger=karma,
        patterns_path=patterns_path,
        active_judges=active_judge_ids,  # لحماية القاضي الأخير من الحظر
    )
    
    # Visual Tracking
    case_id_counter = 100
    trade_events = []
    judgment_history = []
    governor_history = [] # Track status for UI
    equity_history = [] 
    trades_ledger = []  
    equity_history = [] 
    trades_ledger = []  
    backtest_now_ms = 0 # Track current simulation time
    case_id_counter = 0 # Global Court Case Counter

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
            # In simulation, we ALWAYS want alignment with the backtest clock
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

    # --- 🏗️ INDICATOR LOGGING LAYER ---
    indicator_log_path = os.path.join(log_dir, "flashback_swingmacd_TF_15m.log")
    indicator_engine = SwingMACD_Sovereign_V4() # Dedicated engine for per-candle tracking

    async def sovereign_trigger(payload):
        nonlocal backtest_now_ms, case_id_counter, governor_history
        ts_raw = payload.get("timestamp") or payload.get("time")
        symbol = payload.get("symbol")
        price = payload.get("close")
        
        # Consistent TS resolving
        ts_ms = resolve_ts(ts_raw)
        backtest_now_ms = ts_ms # Sync our global backtest clock
        
        # � Sovereign Power Metrics
        def check_sovereign_power(df, current_payload):
            if len(df) < 10: return False
            avg_vol = df['volume'].iloc[-10:].mean()
            vol_spike = current_payload['volume'] > (avg_vol * 1.5)
            
            # Velocity: Price change in last 3 candles
            p_start = df['close'].iloc[-3]
            p_end = current_payload['close']
            velocity = abs(p_end - p_start) / p_start * 1000
            is_fast = velocity > 15 # Sovereign Threshold
            
            return vol_spike and is_fast

        # �🛡️ Guardian Structural Check
        current_idx = len(warehouse.buffers.get(f"{symbol}_{timeframe}", []))
        df_uranus = warehouse.get_df(symbol, timeframe)
        
        # 🧛‍♂️ V-Power Expansion Metric (110% Theory)
        def check_v_power(uranus, current_side, current_price):
            if not uranus.swing_highs or not uranus.swing_lows: return False, 0
            
            try:
                if current_side == "SHORT":
                    # Current Wave: From last Swing High to last Swing Low
                    last_sh = uranus.swing_highs[-1][1]
                    last_sl = uranus.swing_lows[-1][1]
                    wave_len = last_sh - last_sl
                    if wave_len <= 0: return False, 0
                    
                    # Recovery: From SL up to current price
                    recovery = current_price - last_sl
                    ratio = recovery / wave_len
                    return ratio > 1.10, ratio
                    
                elif current_side == "LONG":
                    last_sh = uranus.swing_highs[-1][1]
                    last_sl = uranus.swing_lows[-1][1]
                    wave_len = abs(last_sh - last_sl)
                    if wave_len <= 0: return False, 0
                    
                    recovery = abs(current_price - last_sh)
                    ratio = recovery / wave_len
                    return ratio > 1.10, ratio
            except:
                pass
            return False, 0

        # sniper_events will hold our high-confidence triggers
        sniper_events = []
        
        if current_idx > 30:
            # 1. 🧛‍♂️ SNIPER SWEEP (The Underground Solution)
            # Find the extreme of the last 30 candles (More Major)
            lookback = 30
            recent_low = df_uranus['low'].iloc[-lookback:-1].min()
            recent_high = df_uranus['high'].iloc[-lookback:-1].max()
            current_low = payload['low']
            current_high = payload['high']
            current_close = payload['close']
            current_vol = payload['volume']
            avg_vol = df_uranus['volume'].iloc[-20:].mean()
            
            # CLIMAX CHECK: Volume must be > 1.5x average to consider it a "Final Sweep"
            is_climax = current_vol > (avg_vol * 1.5)
            
            # Bullish Sweep + Climax = Sniper Exit for SHORTS
            if current_low < recent_low and current_close > recent_low and is_climax:
                sniper_events.append({"type": "SNIPER_SWEEP", "direction": "UP", "description": "Underground Bullish Sweep + Volume Climax"})
            
            # Bearish Sweep + Climax = Sniper Exit for LONGS
            if current_high > recent_high and current_close < recent_high and is_climax:
                sniper_events.append({"type": "SNIPER_SWEEP", "direction": "DOWN", "description": "Underground Bearish Sweep + Volume Climax"})

        # 2. Standard Uranus Checks (Selective)
        # We increase swing_len dynamically to 5 to ignore wiggles
        uranus.swing_len = 5
        struct_events = uranus.process_candle(df_uranus, current_idx - 1) if current_idx > 10 else []
        
        warehouse.update_candle(payload)
        
        # FIX: Get real position early for both Guardian and Council
        current_pos = simulator.get_position(symbol)
        v2_pos = {
            "side": current_pos.get("side", "NONE"),
            "amount": current_pos.get("amount", 0.0),
            "entry_price": current_pos.get("entry_price", 0.0)
        } if current_pos else {"side": "NONE", "amount": 0.0, "entry_price": 0.0}
        current_side = v2_pos.get('side', 'NONE')

        from src.core.bus import ArenaEvent
        # 🏛️ Standard Protocol: Attach DF to payload for Judges (Investigator)
        payload["df"] = df_uranus.iloc[:current_idx]
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_Bull")
        
        # Activate SL/TP
        await simulator.on_ohlcv_update(event)
        
        # Update all judges (This will sync DF to Judge_Investigator if it supports on_market_ohlcv_sync)
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)

        # 📊 RECORD INDICATOR STATE (Per Candle)
        ind_results = indicator_engine.calculate(df_uranus.iloc[:current_idx], output_format='dataclass')
        
        # 🏛️ UPDATE GOVERNOR
        results_v4 = ind_results.get('dataclass') if 'dataclass' in ind_results else ind_results
        swings_v4 = results_v4.get('swings', [])
        governor.evaluate_market_consciousness(
            {'instability': 0.1},
            swings_v4
        )
        governor_history.append({
            "timestamp": ts_ms,
            "state": governor.state.regime.name,
            "regime": governor.active_regime.value
        })

        if ind_results.get('market_context'):
            ctx = ind_results['market_context']
            ind_payload = {
                "timestamp": ts_ms,
                "price": price,
                "trend": ctx.trend,
                "state": ctx.state,
                "bias": ctx.bias,
                "confidence": ctx.confidence,
                "structure_strength": ctx.structure_strength,
                "fatigue_index": ctx.fatigue_index,
                "efficiency": ctx.efficiency_score,
                "retracement_ratio": ctx.retracement_ratio,
                "chord_warning": ctx.chord_warning,
                "is_50_safe": ind_results.get('is_50_barrier_safe', True),
                "sovereign_alert": ctx.sovereign_alert
            }
            with open(indicator_log_path, 'a', encoding='utf-8') as f_ind:
                f_ind.write(json.dumps(ind_payload) + "\n")

        # 🏛️ Convene Council (Clean call)
        await council.convene(
            {symbol: price},
            position=v2_pos,
            governor_state=governor.state.regime.name
        )
        
        # 📈 Record Equity for MDD
        equity_history.append(simulator.get_total_equity())
        
        # Record for Chart
        votes_count = len(council.last_votes) if hasattr(council, 'last_votes') else -1
        if votes_count > 0:
            case_id_counter += 1 # New Court Case
            from src.court2.mizan import decide
            direction, confidence, sc = decide(council.last_votes)
            
            # --- 🛡️ SOVEREIGN JUDICIAL PROTOCOL ---
            # Record judgment for report (including all votes)
            current_judgment = {
                "case_id": case_id_counter, 
                "timestamp": ts_ms,
                "price": price,
                "direction": direction,
                "confidence": confidence * 100,
                "internal_classification": "WAIT", # Default
                "votes": []
            }
            
            for v in council.last_votes:
                current_judgment["votes"].append({
                    "judge": v.judge_id,
                    "direction": v.decision,
                    "confidence": v.confidence * 100,
                    "reason": v.justification
                })

            # Update simulator price so Market Orders work
            simulator.current_prices[symbol] = price
            
            # 🛡️ Track Mother Range for Visualization (Judge V4 Specifics)
            judge_v4 = next((j for j in judges if j.__class__.__name__ == "Strategy_Judge_Sovereign_V4_Supreme"), None)
            v9_vars = getattr(judge_v4, 'vars', {}) if judge_v4 else {}
            m_range = v9_vars.get("mother_range")
            current_intent = v9_vars.get("last_wave_event", "SCANNING")
            
            current_judgment["mother_range"] = m_range
            current_judgment["intent"] = current_intent
            current_judgment["is_top_hunt"] = (current_intent == "Wave 5 Complete")
            current_judgment["is_bottom_hunt"] = (current_intent == "Wave C Complete")
            
            judgment_history.append(current_judgment)

            # 🏛️ BROADCAST TO ARCHIVIST: Published automatically by CouncilSession.convene

            # --- 🛡️ GUARDIAN SNIPER EXIT (Sweep & Major MSS) ---
            if current_side != "NONE":
                entry_p = v2_pos.get('entry_price', 0.0)
                # SOVEREIGN POWER CHECK: Only rescue if the move has REAL strength (The Underground Goal)
                has_power = check_sovereign_power(df_uranus, payload)
                
                # If we are comfortably in profit, we let it breathe, UNLESS there's an extreme power reversal
                is_in_profit = (current_side == "LONG" and price > entry_p) or \
                               (current_side == "SHORT" and price < entry_p)
                
                # Logic: Exit IF (NOT in profit AND Structural Break) OR (Extreme Power Reversal)
                should_exit = False
                exit_reason = ""
                
                if not is_in_profit:
                    # Low-profit or Loss: Be aggressive with structural breaks
                    for sev in sniper_events:
                        if (current_side == "LONG" and sev["direction"] == "DOWN") or (current_side == "SHORT" and sev["direction"] == "UP"):
                            should_exit, exit_reason = True, f"🛡️ RESCUE (Sweep): {sev['description']}" ; break
                    
                    if not should_exit:
                        for sev in struct_events:
                            if isinstance(sev, MarketStructureEvent) and sev.type == "MSS":
                                if (current_side == "LONG" and sev.direction == "DOWN") or (current_side == "SHORT" and sev.direction == "UP"):
                                    should_exit, exit_reason = True, f"🛡️ RESCUE (MSS): {sev.description}" ; break
                
                # EXTREME POWER REVERSAL: Catch the "Change in Power" even if in profit (The Circle in the Image)
                has_power = check_sovereign_power(df_uranus, payload)
                is_v_power, v_ratio = check_v_power(uranus, current_side, price)

                # if not should_exit:
                #     if is_v_power:
                #         should_exit, exit_reason = True, f"🛡️ V-POWER EXIT ({v_ratio:.1%}): Impulse Expansion"
                #     elif has_power:
                #         for sev in struct_events:
                #             if isinstance(sev, MarketStructureEvent) and sev.type == "MSS":
                #                  if (current_side == "LONG" and sev.direction == "DOWN") or (current_side == "SHORT" and sev.direction == "UP"):
                #                      should_exit, exit_reason = True, f"🛡️ SOVEREIGN POWER EXIT: {sev.description}" ; break

                if should_exit:
                    print(f"   [� SOVEREIGN] {exit_reason} | Strength Detected! Closing {current_side} @ {price}")
                    await simulator.create_order(symbol=symbol, side="EXIT", type="MARKET", amount=v2_pos.get('amount', 0.0))
                    trade_events.append({"timestamp": ts_ms, "action": "EXIT", "price": price, "size": v2_pos.get('amount', 0.0), "guardian": True, "reason": exit_reason})
                    return

            if direction in ["BUY", "SELL", "EXIT"] and confidence >= 0.01:
                # 🛡️ POSITION GUARD: Prevent opening multiple positions in the same direction or exiting if NONE
                current_side = v2_pos.get('side', 'NONE')
                
                if direction == "EXIT" and current_side == "NONE":
                    return
                
                if (direction == "BUY" and current_side == "LONG") or \
                   (direction == "SELL" and current_side == "SHORT"):
                    return

                # 🏛️ GOVERNOR GATE: Consult the Supreme Brain before entry
                if direction in ["BUY", "SELL"]:

                    if not governor.is_participation_allowed(
                        "Sovereign_V4_Supreme"
                    ):
                        print(
                            f"[🏛️ GOVERNOR] BLOCK: "
                            f"State is {governor.state.regime.name}"
                        )
                        return
                # Calculate Qty: 20% of capital with 5x leverage * Governor Multiplier
                risk_mult = governor.get_risk_multiplier()
                equity = simulator.get_total_equity()
                leveraged_usdt = equity * 0.2 * 5.0 * risk_mult
                qty = leveraged_usdt / price
                
                print(f"   [COUNCIL #{case_id_counter}] Verdict: {direction} | Qty: {qty:.4f} @ {price} | Mult: {risk_mult}x")

                # Direct synchronous execution to avoid Race Conditions (Prevents Liquidation Loop)
                # FIX: Capture the order result and process event synchronously for Determinism
                order_side = "LONG" if direction == "BUY" else ("SHORT" if direction == "SELL" else "EXIT")
                order_result = await simulator.create_order(
                    symbol=symbol,
                    side=order_side,
                    type="MARKET",
                    amount=qty if direction != "EXIT" else v2_pos.get('amount', 0.0)
                )
                
                if order_result and "order_id" in order_result:
                    oid = order_result["order_id"]
                    import sqlite3
                    conn_db = sqlite3.connect(simulator.db_path)
                    cursor_db = conn_db.cursor()
                    cursor_db.execute("SELECT order_id, symbol, side, type, price, amount, status, timestamp, pnl FROM orders WHERE order_id = ?", (oid,))
                    row = cursor_db.fetchone()
                    conn_db.close()
                else:
                    row = None

                if row:
                    # Map DB columns to payload
                    trade_payload = {
                        "order_id": row[0],
                        "symbol": row[1],
                        "side": row[2],
                        "type": row[3],
                        "price": row[4],
                        "amount": row[5],
                        "status": row[6],
                        "timestamp": row[7],
                        "pnl": row[8]
                    }

                    # FORCE Timestamp to Backtest Time for visual alignment!
                    trade_payload['timestamp'] = backtest_now_ms
                    
                    # Force FILLED status if needed
                    if trade_payload.get('status') == 'PENDING':
                         trade_payload['status'] = 'FILLED' 

                    # Call the recorder synchronously
                    from src.core.bus import ArenaEvent
                    await on_trade_event(ArenaEvent(priority=1, topic="trade.order_status", payload=trade_payload, sender="Simulator_Sync"))

    # bus.subscribe("trade.order_status", on_trade_event) # ❌ ABANDONED FOR DETERMINISM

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
    ledger_path = os.path.join(project_root, "logs", "flashback_trades_TF_15m.log")
    with open(ledger_path, 'w', encoding='utf-8') as f:
        for entry in trade_events:
            f.write(json.dumps(entry) + "\n")
    print(f"📝 Trade Ledger saved to: {ledger_path}")
    
    # 7.5 CALCULATE SOVEREIGN WAVES for export
    print("🧬 Calculating Sovereign Waves (V4 Supreme Engine) for export...")
    engine = SwingMACD_Sovereign_V4()
    results = engine.calculate(chart_df, include_waves=True, output_format='dataclass')
    
    def add_truth_layer(swings_df: pd.DataFrame):
        swings_df = swings_df.copy()
        if len(swings_df) < 2: return swings_df
        # طول كل موجة
        # V3 has absolute price difference, but let's re-calculate here for chart layers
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
    # V2/V3 Compatibility: Check for 'swings' list of objects first
    if results.get('swings'):
        for s in results['swings']:
            sw_list.append({
                "timestamp": s.timestamp if hasattr(s, 'timestamp') else s.get('timestamp'),
                "price": float(s.price if hasattr(s, 'price') else s.get('price')),
                "type": "HIGH" if (getattr(s, 'type', None) or s.get('type')) == "HIGH" else "LOW"
            })
    else:
        # Fallback to candle scanning (V3 style)
        for r in results.get('candles', []):
            if r.get('swing_type'):
                sw_list.append({
                    "timestamp": r.get('timestamp'),
                    "price": float(r.get('price_at_swing')),
                    "type": "HIGH" if r.get('swing_type') == "High Swing" else "LOW"
                })
    
    print(f"📊 Extracted {len(sw_list)} swings for overlay.")
    if len(sw_list) > 0:
        print(f"🔍 Sample Swing: {sw_list[0]}")
    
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
            raw_ts = r.get('timestamp')
            if raw_ts is None: continue
            
            ts_obj = pd.to_datetime(raw_ts)
            ms_ts = int(ts_obj.value // 10**6)
            
            sw_item = {
                "timestamp": ms_ts,
                "price": float(r.get('price_at_swing')),
                "type": "HIGH" if sw_type == "High Swing" else "LOW",
                "label": r.get('swing_structure') or ("H" if sw_type == "High Swing" else "L"),
                "color": "#ff3131" if sw_type == "High Swing" else "#39ff14"
            }
            
            # Add Truth Toggles if found in swings_df
            if not swings_df.empty:
                # Find matching row in swings_df by price/type/timestamp effectively
                match = swings_df[swings_df['timestamp'] == r.get('timestamp')]
                if not match.empty:
                    row = match.iloc[0]
                    if row.get("compression"): 
                        sw_item["label"] = "السوق يختنق ⚠️"
                        sw_item["color"] = "#ffcc00" # Warning Gold
                    if row.get("breakout_valid"): 
                        sw_item["label"] = "الهروب الصاروخي 🚀"
                        sw_item["color"] = "#00ffff" # Cyan for Expansion

            swings_data.append(sw_item)

    # 🗂️ MARKET STATE VISUALIZATION (V4 Engine States)
    last_v4_state = None
    for r in results.get('candles', []):
        curr_v4_state = r.get('market_state_name')
        if curr_v4_state and curr_v4_state != last_v4_state:
            ts_obj = pd.to_datetime(r['timestamp'])
            ms_ts = int(ts_obj.value // 10**6)
            swings_data.append({
                "timestamp": ms_ts,
                "price": float(r['high'] * 1.005),
                "type": "STATE",
                "label": f"🏛️ {curr_v4_state}",
                "color": "#ffea00" # GOLD
            })
            last_v4_state = curr_v4_state
            
    # 🏛️ MOTHER RANGE VISUALIZATION (From V4 Engine States)
    range_boxes = []
    active_range_start = None
    
    # Scan candles for RANGE states
    candles = results.get('candles', [])
    for i, r in enumerate(candles):
        curr_v4_state = r.get('market_state_name', '')
        if "RANGE" in curr_v4_state:
            if active_range_start is None:
                active_range_start = i
        else:
            if active_range_start is not None:
                # Range ended
                # Range ended
                r_start_ts = int(pd.to_datetime(candles[active_range_start]['timestamp']).value // 10**6)
                r_end_ts = int(pd.to_datetime(candles[i-1]['timestamp']).value // 10**6)
                
                # Get max/min in this range from the data
                sub_df = chart_df.iloc[active_range_start:i]
                range_boxes.append({
                    "start_ts": r_start_ts,
                    "end_ts": r_end_ts,
                    "high": float(sub_df['high'].max()),
                    "low": float(sub_df['low'].min()),
                    "color": "rgba(255, 255, 255, 0.1)" # Semi-transparent white
                })
                active_range_start = None

    # Handle active range at end
    if active_range_start is not None:
        r_start_ts = int(pd.to_datetime(candles[active_range_start]['timestamp']).value // 10**6)
        r_end_ts = int(pd.to_datetime(candles[-1]['timestamp']).value // 10**6)
        sub_df = chart_df.iloc[active_range_start:]
        range_boxes.append({
            "start_ts": r_start_ts,
            "end_ts": r_end_ts,
            "high": float(sub_df['high'].max()),
            "low": float(sub_df['low'].min()),
            "color": "rgba(255, 255, 255, 0.1)"
        })
    # 🏛️ STRUCTURAL GEOMETRIC LINES (Trendlines for Triangles/Megaphones)
    structural_lines = []
    
    # Scan candles for GEOMETRIC states
    candles = results.get('candles', [])
    swings = results.get('swings', [])
    
    for i, r in enumerate(candles):
        state = r.get('market_state_name', '')
        if state in ["RANGE_CONTRACTING", "RANGE_EXPANDING"]:
            # Find the last 4 swings that formed this state
            # Current index in candles is i
            swings_up_to_now = [s for s in swings if s.index <= i]
            if len(swings_up_to_now) >= 4:
                s1, s2, s3, s4 = swings_up_to_now[-4:]
                
                # Check if we already added a line for this sequence to avoid duplicates
                line_id = f"{state}_{s1.index}_{s4.index}"
                if not any(l.get('id') == line_id for l in structural_lines):
                    # Line 1: Connect Highs
                    highs = [s for s in [s1, s2, s3, s4] if s.type == 'HIGH']
                    if len(highs) >= 2:
                        structural_lines.append({
                            "id": line_id + "_top",
                            "points": [
                                {"timestamp": int(pd.to_datetime(highs[0].timestamp).value // 10**6), "value": float(highs[0].price)},
                                {"timestamp": int(pd.to_datetime(highs[-1].timestamp).value // 10**6), "value": float(highs[-1].price)}
                            ],
                            "color": "#ffea00" if state == "RANGE_CONTRACTING" else "#ff3131",
                            "dash": state == "RANGE_CONTRACTING"
                        })
                    
                    # Line 2: Connect Lows
                    lows = [s for s in [s1, s2, s3, s4] if s.type == 'LOW']
                    if len(lows) >= 2:
                        structural_lines.append({
                            "id": line_id + "_bottom",
                            "points": [
                                {"timestamp": int(pd.to_datetime(lows[0].timestamp).value // 10**6), "value": float(lows[0].price)},
                                {"timestamp": int(pd.to_datetime(lows[-1].timestamp).value // 10**6), "value": float(lows[-1].price)}
                            ],
                            "color": "#ffea00" if state == "RANGE_CONTRACTING" else "#39ff14",
                            "dash": state == "RANGE_CONTRACTING"
                        })

    sim_start_ms = int(pd.to_datetime(start_ts).value // 10**6)
    sim_start_price = float(chart_df.loc[start_ts, 'low']) * 0.9998
    swings_data.append({
        "timestamp": sim_start_ms,
        "price": sim_start_price,
        "type": "SIM_START",
        "label": "🚀 SIM START",
        "color": "#007bff" # Blue like the user requested
    })
    
    # 🛡️ 50% BARRIER VIOLATION MARKERS
    for r in results.get('candles', []):
        alert = r.get('sovereign_alert')
        if isinstance(alert, str) and "50% BARRIER VIOLATED" in alert:
            ts_obj = pd.to_datetime(r['timestamp'])
            ms_ts = int(ts_obj.value // 10**6)
            swings_data.append({
                "timestamp": ms_ts,
                "price": float(r['low'] * 0.995),
                "type": "VIOLATION",
                "label": "⚠️ 50% BARRIER",
                "color": "#ff3131"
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
    
    # 🗺️ TRADE MAPPING LOGIC with Case ID
    for t in trade_events:
        action = "BUY" if t['action'] == "LONG" else ("SELL" if t['action'] == "SHORT" else "EXIT")
        
        # Link to Judgment/Case ID
        case_id = "#"
        # Find closest judgment before or equal to this timestamp
        closest_jd = None
        for jd in judgment_history:
            if abs(jd['timestamp'] - t['timestamp']) < 60000: # Within 1 minute tolerance
                closest_jd = jd
                break
        
        if closest_jd:
            case_id = str(closest_jd.get('case_id', '?'))

        mapped_trades.append({
            "timestamp": t['timestamp'], # Already in ms from backtest_now_ms
            "price": float(t['price']),
            "action": action,
            "case_id": case_id
        })

    # 8. READ CANVAS TEMPLATE
    template_path = os.path.join(os.path.dirname(__file__), "..", "src", "web", "templates", "canvas_pro.html")
    with open(template_path, 'r', encoding='utf-8') as f:
        html_template = f.read()
       # Calculate final state for report metrics
    # results = sovereign.calculate(df, output_format='dataclass', include_waves=True) # This line is already present earlier in the function
    final_state = "UNDEFINED"
    if results.get('market_context'):
        ctx = results['market_context']
        # V2 compatibility: state might be missing
        final_state = getattr(ctx, 'state', ctx.market_intent if hasattr(ctx, 'market_intent') else 'V2_ANALYSIS')

    # 9. CREATE STANDALONE DATAFEED
    standalone_datafeed = """
        // 🔒 STANDALONE DATA - INJECTED BY SOVEREIGN EXPORT ENGINE
        window.SOVEREIGN_CANDLE_DATA = {CANDLE_DATA};
        window.SOVEREIGN_TRADE_EVENTS = {TRADE_EVENTS};
        window.SOVEREIGN_SWINGS_DATA = {SWINGS_DATA};
        window.SOVEREIGN_JUDGMENTS = {JUDGMENTS};
        window.SOVEREIGN_METRICS = {METRICS};
        window.SOVEREIGN_RANGE_BOXES = {RANGE_BOXES};
        window.SOVEREIGN_STRUCTURAL_LINES = {STRUCTURAL_LINES};
        window.SOVEREIGN_GOVERNOR_HISTORY = {GOVERNOR_HISTORY};
        
        // --- OVERRIDE SYSTEM FUNCTIONS (v10 STANDALONE FIX) ---
        window.updateHUD = function() {
            const m = SOVEREIGN_METRICS;
            document.getElementById('hud-balance').innerText = '$' + m.final_balance.toLocaleString();
            
            // 🧠 GOVERNOR HUD INJECTION
            const latestGov = SOVEREIGN_GOVERNOR_HISTORY[SOVEREIGN_GOVERNOR_HISTORY.length - 1] || {};
            const govState = latestGov.state || 'SLEEP';
            const govRegime = latestGov.regime || 'UNKNOWN';
            
            document.getElementById('hud-price').innerText = 'JUDGE: ' + (m.market_state || 'UNDEFINED') + ' | GOV: ' + govState;
            document.getElementById('hud-price').style.color = govState === 'ACTIVE' ? '#39ff14' : (govState === 'SLEEP' ? '#7d8590' : '#ffea00');
            
            document.getElementById('hud-status').innerText = 'PnL: ' + (m.pnl >= 0 ? '+' : '') + '$' + m.pnl.toFixed(2) + ' (' + m.pnl_pct.toFixed(2) + '%)';
            document.getElementById('hud-status').style.color = m.pnl >= 0 ? '#39ff14' : '#ff3131';
        };

        window.injectSovereignWaves = function() {
            const chart = sovereignInternalChart;
            if (!chart || !SOVEREIGN_SWINGS_DATA.length) return;
            
            // 🛡️ REGISTER CUSTOM MOTHER RANGE OVERLAY (v10 Fix)
            klinecharts.registerOverlay({
                name: 'sovereignMotherRange',
                needDefaultPointFigure: false,
                needDefaultXAxisFigure: false,
                needDefaultYAxisFigure: false,
                createPointFigures: ({ overlay, coordinates }) => {
                    if (coordinates.length === 2) {
                        const styles = overlay.styles || {};
                        const rectStyles = styles.rect || {};
                        const textStyles = styles.text || {};
                        return [
                            {
                                type: 'rect',
                                attrs: {
                                    x: Math.min(coordinates[0].x, coordinates[1].x),
                                    y: Math.min(coordinates[0].y, coordinates[1].y),
                                    width: Math.abs(coordinates[0].x - coordinates[1].x),
                                    height: Math.abs(coordinates[0].y - coordinates[1].y)
                                },
                                styles: {
                                    style: 'stroke_fill',
                                    color: rectStyles.fillColor || 'rgba(197, 160, 89, 0.35)',
                                    borderColor: rectStyles.strokeColor || 'rgba(197, 160, 89, 0.8)',
                                    borderSize: rectStyles.strokeWidth || 1.5
                                }
                            },
                            {
                                type: 'text',
                                attrs: {
                                    x: Math.min(coordinates[0].x, coordinates[1].x) + 5,
                                    y: Math.min(coordinates[0].y, coordinates[1].y) + 5,
                                    text: overlay.extendData || ''
                                },
                                styles: {
                                    color: textStyles.color || '#c5a059',
                                    family: textStyles.family || 'Outfit',
                                    size: textStyles.size || 12,
                                    weight: 'bold'
                                }
                            }
                        ];
                    }
                    return [];
                }
            });

            const points = SOVEREIGN_SWINGS_DATA.map(s => ({ timestamp: s.timestamp, value: s.price }));
            chart.createOverlay({
                name: 'sovereignWaves',
                id: 'sovereign_zigzag_main',
                groupId: 'sovereign_waves',
                points: points,
                extendData: SOVEREIGN_SWINGS_DATA,
                visible: true,
                zLevel: 999
            });
            
            // 🟦 INJECT RANGE BOXES (Mother Range Areas) - Sovereign Final Fix
            if (window.SOVEREIGN_RANGE_BOXES) {
                window.SOVEREIGN_RANGE_BOXES.forEach((box, index) => {
                    chart.createOverlay({
                        name: 'sovereignMotherRange',
                        id: 'sovereign_mother_range_' + index,
                        groupId: 'sovereign_mother_ranges',
                        extendData: 'Mother Range Area',
                        visible: true,
                        zLevel: 10, // Bring forward slightly
                        points: [
                            { timestamp: box.start_ts, value: box.high },
                            { timestamp: box.end_ts, value: box.low }
                        ],
                        styles: { 
                            rect: { 
                                fillColor: box.color || 'rgba(197, 160, 89, 0.35)', // Slightly more opaque
                                strokeColor: 'rgba(197, 160, 89, 0.8)', 
                                strokeWidth: 1.5 
                            },
                            text: {
                                color: '#c5a059',
                                family: 'Outfit',
                                size: 12
                            }
                        }
                    });
                });
            }

            // 📐 INJECT STRUCTURAL GEOMETRIC LINES (Trendlines)
            if (window.SOVEREIGN_STRUCTURAL_LINES) {
                window.SOVEREIGN_STRUCTURAL_LINES.forEach((line, index) => {
                    chart.createOverlay({
                        name: 'segment',
                        id: 'sovereign_struct_line_' + index,
                        groupId: 'sovereign_structural_geometrics',
                        points: line.points,
                        visible: true,
                        styles: {
                            line: {
                                color: line.color || '#ffea00',
                                size: 2,
                                dash: line.dash ? [5, 5] : []
                            }
                        }
                    });
                });
            }

            // 📐 INJECT STRUCTURAL GEOMETRIC LINES (Trendlines)
            if (window.SOVEREIGN_STRUCTURAL_LINES) {
                window.SOVEREIGN_STRUCTURAL_LINES.forEach((line, index) => {
                    chart.createOverlay({
                        name: 'segment',
                        id: 'sovereign_struct_line_' + index,
                        groupId: 'sovereign_structural_geometrics',
                        points: line.points,
                        visible: true,
                        styles: {
                            line: {
                                color: line.color || '#ffea00',
                                size: 2,
                                dash: line.dash ? [5, 5] : []
                            }
                        }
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

                        // 3. CASE ID (The "115" style)
                        if (d.case_id && d.case_id !== '#' && d.case_id !== '?') {
                            figures.push({
                                type: 'text',
                                attrs: {
                                    x: coord.x,
                                    y: isBuy ? coord.y + 55 : (isSell ? coord.y - 70 : coord.y - 60),
                                    text: '#' + d.case_id,
                                    align: 'center',
                                    baseline: 'middle'
                                },
                                styles: { 
                                    color: '#ffffff',
                                    size: 14,
                                    family: 'Outfit',
                                    weight: 'bold'
                                }
                            });
                        }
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
    standalone_datafeed = standalone_datafeed.replace("{STRUCTURAL_LINES}", json.dumps(structural_lines))
    standalone_datafeed = standalone_datafeed.replace("{METRICS}", json.dumps({
        "initial_balance": 5000.0,
        "final_balance": final_bal,
        "total_equity": total_equity,
        "pnl": pnl,
        "pnl_pct": pnl_pct,
        "mdd": mdd,
        "market_state": final_state,
        "trades_count": len(trade_events)
    }))    
    
    standalone_datafeed = standalone_datafeed.replace("{GOVERNOR_HISTORY}", json.dumps(governor_history))
    # 10. INJECT DATA INTO TEMPLATE
    # Simply inject the standalone script at the beginning of the script tag
    html_standalone = html_template.replace("<script>", f"<script>\n{standalone_datafeed}\n")
    
    # Update title with Sovereign State
    final_state = "UNDEFINED"
    if results.get('market_context'):
        ctx = results['market_context']
        final_state = getattr(ctx, 'state', ctx.market_intent if hasattr(ctx, 'market_intent') else 'V2_ANALYSIS')
        
    html_standalone = html_standalone.replace(
        "Sovereign Canvas Pro | كانفاس السيادة المحترف",
        f"🦁 {final_state} | Sovereign V3 Flashback | {start_ts.strftime('%Y-%m-%d')}"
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
    
    # 🩹 FIX: Inject Time Format & Styles (v10-beta1 solution)
    chart_init_line = "const chart = klinecharts.init('chart-container');"
    chart_style_fix = """
            // 🕒 ADVANCED TIME FORMAT & STYLE FIX (Confirmed v10-beta1 API)
            const chart = klinecharts.init('chart-container', {
                formatter: {
                    formatDate: (params) => {
                        const { timestamp, type } = params;
                        const date = new Date(timestamp);
                        const hours = date.getHours().toString().padStart(2, '0');
                        const minutes = date.getMinutes().toString().padStart(2, '0');
                        const day = date.getDate().toString().padStart(2, '0');
                        const month = (date.getMonth() + 1).toString().padStart(2, '0');
                        const year = date.getFullYear();
                        
                        // For X-Axis Tick Labels
                        if (type === 'xAxis') {
                            return `${day}/${month} ${hours}:${minutes}`;
                        }
                        // For Crosshair Tooltip
                        return `${year}-${month}-${day} ${hours}:${minutes}`;
                    }
                }
            });
            
            chart.setStyles({
                xAxis: {
                    tickText: { family: 'Outfit', size: 10, color: '#7d8590' }
                },
                crosshair: {
                    horizontal: { text: { family: 'Outfit', weight: 'bold' } },
                    vertical: {
                        text: { family: 'Outfit', weight: 'bold' }
                    }
                },
                grid: {
                    horizontal: { show: true, color: '#1a1d23' },
                    vertical: { show: true, color: '#1a1d23' }
                }
            });
    """
    if chart_init_line in html_standalone:
        html_standalone = html_standalone.replace(chart_init_line, chart_style_fix)
        print("✅ Injected ADVANCED X-Axis Time Format Fix (v10 API)")
    
    # 11. SAVE STANDALONE HTML
    reports_dir = os.path.join(project_root, "reports", "flashback")
    logs_dir = os.path.join(project_root, "logs")
    os.makedirs(reports_dir, exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = os.path.join(reports_dir, f"bull_run_canvas_{ts}.html")
    logs_path = os.path.join(logs_dir, "flashback_cognition.log")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_standalone)
    
    print(f"\n📈 Standalone Canvas Ready: {os.path.abspath(output_path)}")
    print(f"\n🧠 Flashback Cognition Log: {os.path.abspath(logs_path)}")
    print(f"💰 Final Metrics:")
    print(f"   Initial Balance: $5,000.00")
    print(f"   Final Equity: ${total_equity:.2f}")
    print(f"   PnL: ${pnl:+.2f} ({pnl_pct:+.2f}%)")
    print(f"   Max Drawdown: {mdd:.2f}%")
    print(f"   Trades Executed: {len(trade_events)}")

    # ─────────────────────────────────────────────
    # 🧠 SOVEREIGN LEARNING: تحديث التعلم التراكمي
    # ─────────────────────────────────────────────
    print("\n" + "="*60)
    print("🧠 SOVEREIGN LEARNING — Post-Session Update")
    print("="*60)

    # 1. ReinforcementLayer: حساب أداء الصفقات وتعديل أوزان القضاة
    if trade_events:
        # بناء قائمة الصفقات المكتملة (دخول + خروج)
        open_trade = None
        for t in trade_events:
            action = t.get('action')
            if action in ['LONG', 'SHORT']:
                open_trade = t
            elif action == 'EXIT' and open_trade:
                entry_p = open_trade.get('price', 0.0)
                exit_p = t.get('price', 0.0)
                direction = open_trade.get('action', 'LONG')
                if entry_p > 0:
                    if direction == 'LONG':
                        pnl_trade_pct = (exit_p - entry_p) / entry_p
                    else:
                        pnl_trade_pct = (entry_p - exit_p) / entry_p
                    pnl_trade_abs = pnl_trade_pct * (open_trade.get('size', 0.0) * entry_p)

                    # احصل على نظام السوق من governor_history في وقت الدخول
                    entry_ts = open_trade.get('timestamp', 0)
                    regime_at_entry = "TRANSITION"
                    for gh in governor_history:
                        if gh['timestamp'] <= entry_ts:
                            regime_at_entry = gh.get('regime', 'TRANSITION')
                        else:
                            break

                    reinforcement.process_closed_trade(
                        judge_id="Judge_Sovereign_V4_Supreme",
                        pnl=pnl_trade_abs,
                        pnl_pct=pnl_trade_pct,
                        entry_price=entry_p,
                        exit_price=exit_p,
                        direction=direction,
                        regime_at_entry=regime_at_entry,
                        timestamp_ms=t.get('timestamp', 0),
                    )
                open_trade = None

    # 2. عرض ملخص ReinforcementLayer
    rl_summary = reinforcement.get_session_summary()
    print(f"   🎯 Reinforcement Summary:")
    print(f"      Wins: {rl_summary['wins']} | Losses: {rl_summary['losses']}")
    print(f"      Win Rate: {rl_summary['win_rate']:.1%}")
    print(f"      Golden Patterns Total: {rl_summary['golden_patterns_total']}")

    # 3. حفظ حالة Governor وذاكرة AIMetaMemory
    governor.commit_and_save()

    # 4. عرض أوزان القضاة الحالية بعد التحديث
    print("\n   ⚖️ Updated Judge Weights (KarmaLedger):")
    for judge_name, weight in karma.judges_weights.items():
        status = '✅' if weight >= karma.BAN_THRESHOLD else '🚫 BANNED'
        print(f"      {status} {judge_name}: {weight:.3f}")
    print("="*60)
    print("✅ SOVEREIGN LEARNING COMPLETE — Memory saved for next session.")
    print("="*60)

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

