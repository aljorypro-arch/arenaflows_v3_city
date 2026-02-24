"""
⚡📈 الوميض المرتد السيادي - تصدير Canvas المستقل (5m Bull Run Canvas Export)
محرك تدقيق العهد الجديد لاختبار الأداء في ترند صاعد قوي للفريم الزمني 5 دقائق.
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

from src.core.bus import MessageBus, ArenaEvent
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

# Logging Setup
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "reign_flashback_bull_run_canvas_export_5m.log")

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
logger = logging.getLogger("BullRun_Canvas_Export_5m")
print(f"📝 Logging to: {log_file}")

# 🧹 SOVEREIGN ZERO-STATE PROTOCOL
def zero_state_reset(project_root):
    print("🧹 [ZERO-STATE] Purging old files...")
    
    # 1. Logs
    logs_to_clear = [
        os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export_5m.log"),
        os.path.join(project_root, "logs", "flashback_cognition_5m.log"),
        os.path.join(project_root, "logs", "flashback_trades_5m.log"),
        os.path.join(project_root, "logs", "flashback_swingmacd_5m.log"),
        os.path.join(project_root, "logs", "court_5m.log")
    ]
    for l in logs_to_clear:
        if os.path.exists(l):
            try: os.remove(l); print(f"   - Removed {os.path.basename(l)}")
            except: pass

    # 2. Database
    db_path = os.path.join(project_root, "data", "court_flashback", "audit_bull_run_canvas_5m.db")
    if os.path.exists(db_path):
        try: os.remove(db_path); print(f"   - Purged Database: {os.path.basename(db_path)}")
        except: pass
    
    # 3. Karma
    karma_path = os.path.join(project_root, "data", "karma_ledger_bull_run_canvas_5m.json")
    if os.path.exists(karma_path):
        try: os.remove(karma_path); print(f"   - Reset Karma: {os.path.basename(karma_path)}")
        except: pass

async def generate_bull_run_canvas():
    print("\n" + "="*80)
    print("📈🚀 5m BULL RUN CANVAS EXPORT - STANDALONE HTML GENERATOR")
    print("="*80)

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # Safely Reset Everything
    zero_state_reset(project_root)
    
    bus = MessageBus()
    karma_path = os.path.join(project_root, "data", "karma_ledger_bull_run_canvas_5m.json")
    karma = KarmaLedger(storage_path=karma_path)
    
    # 2. Judges Selection
    from src.strategies.active.Judge_Sovereign_V4_Supreme import Strategy_Judge_Sovereign_V4_Supreme
    
    # 🏛️ The Primary Judge (Technical Excellence)
    judge_agent = Strategy_Judge_Sovereign_V4_Supreme("Judge_Sovereign_V4_Supreme", bus)
    await judge_agent.setup()
    judge_agent.weight = 100.0
    
    judges = [judge_agent]
    
    # Council & Infrastructure
    db_dir = os.path.join(project_root, "data", "court_flashback")
    os.makedirs(db_dir, exist_ok=True)
    
    simulator_db_path = os.path.join(db_dir, "simulator_flashback_5m.db")
    if os.path.exists(simulator_db_path):
        try: os.remove(simulator_db_path)
        except: pass
        
    simulator = SovereignExchange("Simulator", bus, initial_balance=5000.0, silent_mode=False)
    simulator.db_path = simulator_db_path
    simulator._init_db()
    await simulator.reset(initial_usdt=5000.0)
    
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=20.0)
    recorder_path = os.path.join(db_dir, "audit_bull_run_canvas_5m.db")
    if os.path.exists(recorder_path):
        try: os.remove(recorder_path); print(f"🧹 Cleared old Judicial DB: {recorder_path}")
        except: pass
            
    recorder = JudicialRecorderDB(db_path=recorder_path)
    council = CouncilSession(judges, None, karma, bus=bus, recorder=recorder)
    
    # --- 🧠 COGNITIVE LAYER ---
    cog_log_path = os.path.join(log_dir, "flashback_cognition_5m.log")
    archivist = CognitionArchivist(bus, log_path=cog_log_path)
    await archivist.start()
    print(f"🧠 Cognition Archivist activated. Traces -> {cog_log_path}")

    # --- 🛡️ GUARDIAN PROTECTION LAYER ---
    uranus = UranusLibrary()
    
    # 4. Data Loading
    symbol = "BTCUSDT"
    timeframe = "5m"
    
    print(f"🔄 Loading {timeframe} data from Parquet...")
    data_path = os.path.join(project_root, "data", "parquet_db", "BTCUSDT_5m.parquet")
    
    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return

    data_df = pd.read_parquet(data_path)
    if 'timestamp' in data_df.columns:
        data_df['timestamp'] = pd.to_datetime(data_df['timestamp'])
        data_df.set_index('timestamp', inplace=True)
    
    # Sort just in case
    data_df.sort_index(inplace=True)
    
    # 🎯 Sovereign Core: Window Slicing (Shortened for speed)
    # 5 days = 5 * 24 * 60 / 5 = 1440 candles
    target_sim_size = 1440 
    
    total_available = len(data_df)
    warmup_size = 300
    
    # We take the tail of the data but leave room for warmup
    if total_available > (target_sim_size + warmup_size):
        # Slice simulation to the end, but count back target_sim_size
        simulation_df = data_df.iloc[-(target_sim_size):]
        # Warmup is the 300 candles immediately BEFORE the simulation start
        sim_start_pos = total_available - target_sim_size
        warmup_df = data_df.iloc[sim_start_pos - warmup_size : sim_start_pos]
        # Chart data includes everything from beginning to end of simulation
        chart_df = data_df.iloc[:total_available]
    else:
        # Fallback if data is too short
        start_idx = warmup_size
        warmup_df = data_df.iloc[:start_idx]
        simulation_df = data_df.iloc[start_idx:]
        chart_df = data_df

    start_ts = simulation_df.index[0]
    end_ts = simulation_df.index[-1]
    
    print(f"🔹 5m Shortened Simulation: {start_ts} to {end_ts}")
    print(f"📊 Analyzing {len(simulation_df)} candles (5 days approx).")

    # 🏛️ INITIALIZE SOVEREIGN GOVERNOR
    trades_log = os.path.join(log_dir, "flashback_trades_5m.log")
    cognition_log = os.path.join(log_dir, "flashback_cognition_5m.log")
    governor = SovereignGovernor(trades_log, cognition_log)
    
    # Visual Tracking
    trade_events = []
    judgment_history = []
    equity_history = [] 
    backtest_now_ms = 0 # Global clock

    def resolve_ts(ts_raw):
        if not ts_raw: return int(time.time() * 1000)
        try:
            if isinstance(ts_raw, (int, float)):
                if ts_raw > 1e11: return int(ts_raw)
                if ts_raw > 1e8: return int(ts_raw * 1000)
            
            dt = pd.to_datetime(ts_raw)
            return int(dt.timestamp() * 1000)
        except:
            return int(time.time() * 1000)

    async def on_trade_event(event):
        nonlocal backtest_now_ms
        p = event.payload
        if p.get("status") in ["FILLED", "PARTIALLY_FILLED"]:
            ts_ms = backtest_now_ms
            if not any(t['timestamp'] == ts_ms and t['action'] == p.get("side") for t in trade_events):
                trade_events.append({
                    "timestamp": ts_ms,
                    "action": p.get("side"),
                    "price": float(p.get("price", 0.0)),
                    "size": float(p.get("amount", 0.0))
                })
                print(f"📝 Trade Recorded: {p.get('side')} {p.get('amount', 0.0)} @ {p.get('price', 0.0)}")

    indicator_log_path = os.path.join(log_dir, "flashback_swingmacd_5m.log")
    indicator_engine = SwingMACD_Sovereign_V4()

    async def sovereign_trigger(payload):
        nonlocal backtest_now_ms
        ts_raw = payload.get("timestamp") or payload.get("time")
        symbol = payload.get("symbol")
        price = payload.get("close")
        
        ts_ms = resolve_ts(ts_raw)
        backtest_now_ms = ts_ms
        
        current_idx = len(warehouse.buffers.get(f"{symbol}_{timeframe}", []))
        df_uranus = warehouse.get_df(symbol, timeframe)
        
        warehouse.update_candle(payload)
        
        current_pos = simulator.get_position(symbol)
        v2_pos = {
            "side": current_pos.get("side", "NONE"),
            "amount": current_pos.get("amount", 0.0),
            "entry_price": current_pos.get("entry_price", 0.0)
        } if current_pos else {"side": "NONE", "amount": 0.0, "entry_price": 0.0}
        current_side = v2_pos.get('side', 'NONE')

        # --- 🛡️ EMERGENCY HARD STOP-LOSS ($20) ---
        if current_side != "NONE":
            entry_price = v2_pos.get('entry_price', 0.0)
            amount = v2_pos.get('amount', 0.0)
            if current_side == "LONG":
                pnl_usd = (price - entry_price) * amount
            else:
                pnl_usd = (entry_price - price) * amount
            
            if pnl_usd <= -20.0:
                print(f"🔥 [EMERGENCY STOP] Capital Risk Detected: {pnl_usd:.2f}$ | Size: {amount} | Price: {price}")
                await simulator.create_order(symbol, "MARKET", "SELL" if current_side == "LONG" else "BUY", amount, price=price)
                return 
        # ----------------------------------------

        from src.core.bus import ArenaEvent
        payload["df"] = df_uranus.iloc[:current_idx]
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_5m")
        
        await simulator.on_ohlcv_update(event)
        
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)

        # 📊 INDICATOR STATE
        ind_results = indicator_engine.calculate(df_uranus.iloc[:current_idx], output_format='dataclass')
        
        # 🏛️ GOVERNOR
        results_v4 = ind_results.get('dataclass') if 'dataclass' in ind_results else ind_results
        swings_v4 = results_v4.get('swings', [])
        governor.evaluate_market_consciousness({'instability': 0.1}, swings_v4)

        if ind_results.get('market_context'):
            ctx = ind_results['market_context']
            ind_payload = {
                "timestamp": ts_ms, "price": price, "trend": ctx.trend, "state": ctx.state,
                "bias": ctx.bias, "confidence": ctx.confidence, "fatigue_index": ctx.fatigue_index
            }
            with open(indicator_log_path, 'a', encoding='utf-8') as f_ind:
                f_ind.write(json.dumps(ind_payload) + "\n")

        # 🏛️ COUNCIL
        await council.convene(
            {symbol: price},
            position=v2_pos,
            governor_state=governor.state.regime.name
        )
        
        equity_history.append(simulator.get_total_equity())
        
        votes_count = len(council.last_votes) if hasattr(council, 'last_votes') else 0
        if votes_count > 0:
            from src.court2.mizan import decide
            direction, confidence, sc = decide(council.last_votes)
            
            # --- 🛡️ SOVEREIGN JUDICIAL PROTOCOL ---
            case_id = f"CASE-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{int(time.time()*1000)%1000000}"
            current_judgment = {
                "case_id": case_id, 
                "timestamp": ts_ms,
                "price": price,
                "direction": direction,
                "confidence": confidence * 100,
                "votes": []
            }
            for v in council.last_votes:
                current_judgment["votes"].append({
                    "judge": v.judge_id,
                    "direction": v.decision,
                    "confidence": v.confidence * 100,
                    "reason": v.justification
                })
            judgment_history.append(current_judgment)

            # Update simulator price
            simulator.current_prices[symbol] = price
            
            if direction in ["BUY", "SELL", "EXIT"] and confidence >= 0.01:
                # Basic position logic
                if direction == "EXIT" and current_side == "NONE": return
                if (direction == "BUY" and current_side == "LONG") or (direction == "SELL" and current_side == "SHORT"): return

                # --- 🦅 SOVEREIGN TREND-LOCK (Safety Layer) ---
                # Check macro trend from indicator context
                macro_trend = ind_results.get('market_context', {}).trend if ind_results.get('market_context') else "NEUTRAL"
                
                if direction == "BUY" and macro_trend == "BEARISH":
                    # print(f"🚫 [TREND-LOCK] Filtered BUY as Macro Trend is BEARISH")
                    return
                if direction == "SELL" and macro_trend == "BULLISH":
                    # print(f"🚫 [TREND-LOCK] Filtered SELL as Macro Trend is BULLISH")
                    return
                # -----------------------------------------------

                # Governor Gate
                if direction in ["BUY", "SELL"]:
                    if not governor.is_participation_allowed("Sovereign_V4_Supreme"):
                        return
                
                risk_mult = governor.get_risk_multiplier()
                # Leveraged sizing for 20x
                leveraged_usdt = simulator.get_total_equity() * 0.2 * 10.0 * risk_mult
                qty = leveraged_usdt / price
                
                order_side = "LONG" if direction == "BUY" else ("SHORT" if direction == "SELL" else "EXIT")
                order_result = await simulator.create_order(
                    symbol=symbol,
                    side=order_side,
                    type="MARKET",
                    amount=qty if direction != "EXIT" else v2_pos.get('amount', 0.0)
                )
                
                if order_result and "order_id" in order_result:
                    # Sync DB to Event
                    import sqlite3
                    conn_db = sqlite3.connect(simulator.db_path)
                    cursor_db = conn_db.cursor()
                    cursor_db.execute("SELECT order_id, symbol, side, price, amount, status FROM orders WHERE order_id = ?", (order_result["order_id"],))
                    row = cursor_db.fetchone()
                    conn_db.close()
                    if row:
                        await on_trade_event(ArenaEvent(priority=1, topic="trade.order_status", payload={
                            "side": row[2], "price": row[3], "amount": row[4], "status": row[5]
                        }, sender="Simulator_5m"))

    # 🧬 Warmup
    print("🧬 Warming up...")
    for ts, row in warmup_df.iterrows():
        payload = {
            "symbol": symbol, "timeframe": timeframe, "timestamp": ts.isoformat(),
            "open": row['open'], "high": row['high'], "low": row['low'], "close": row['close'], "volume": row['volume']
        }
        warehouse.update_candle(payload)
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Warmup")
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'): await j.on_market_ohlcv_sync(event)

    print(f"\n🚀 5m BULL RUN ENGAGE:")
    # Background runners
    tasks = [asyncio.create_task(bus.start()), asyncio.create_task(simulator.run())]

    # Process
    for ts, row in tqdm(simulation_df.iterrows(), total=len(simulation_df)):
        payload = {
            "symbol": symbol, "timeframe": timeframe, "timestamp": ts.isoformat(),
            "open": row['open'], "high": row['high'], "low": row['low'], "close": row['close'], "volume": row['volume']
        }
        await sovereign_trigger(payload)

    print("\n✅ SIMULATION COMPLETE. GENERATING REPORT...")
    
    # Simple Metrics
    total_equity = simulator.get_total_equity()
    final_bal = simulator.balances.get('USDT', 5000.0)
    pnl = total_equity - 5000.0
    pnl_pct = (pnl / 5000.0) * 100

    # 📉 MDD
    mdd = 0.0
    if equity_history:
        peak = equity_history[0]
        for e in equity_history:
            if e > peak: peak = e
            dd = (peak - e) / peak * 100
            if dd > mdd: mdd = dd
    
    # 🧬 Sovereign Waves for export
    engine = SwingMACD_Sovereign_V4()
    results = engine.calculate(chart_df, include_waves=True, output_format='dataclass')
    
    candle_data = []
    for ts, row in chart_df.iterrows():
        candle_data.append({
            "timestamp": int(ts.value // 10**6),
            "open": float(row['open']), "high": float(row['high']), "low": float(row['low']), "close": float(row['close']), "volume": float(row['volume'])
        })

    swings_data = []
    for r in results.get('candles', []):
        if r.get('swing_type'):
            sw_type = r.get('swing_type')
            ts_obj = pd.to_datetime(r['timestamp'])
            swings_data.append({
                "timestamp": int(ts_obj.value // 10**6),
                "price": float(r.get('price_at_swing')),
                "type": "HIGH" if sw_type == "High Swing" else "LOW",
                "label": r.get('swing_structure') or ("H" if sw_type == "High Swing" else "L"),
                "color": "#ff3131" if sw_type == "High Swing" else "#39ff14"
            })

    mapped_trades = []
    for t in trade_events:
        action = "BUY" if t['action'] == "LONG" else ("SELL" if t['action'] == "SHORT" else "EXIT")
        mapped_trades.append({
            "timestamp": t['timestamp'],
            "price": float(t['price']),
            "action": action,
            "case_id": "?"
        })

    # 8. HTML GENERATION
    template_path = os.path.join(os.path.dirname(__file__), "..", "src", "web", "templates", "canvas_pro.html")
    if os.path.exists(template_path):
        with open(template_path, 'r', encoding='utf-8') as f:
            html_template = f.read()

        standalone_datafeed = f"""
            window.SOVEREIGN_CANDLE_DATA = {json.dumps(candle_data)};
            window.SOVEREIGN_TRADE_EVENTS = {json.dumps(mapped_trades)};
            window.SOVEREIGN_SWINGS_DATA = {json.dumps(swings_data)};
            window.SOVEREIGN_JUDGMENTS = {json.dumps(judgment_history)};
            window.SOVEREIGN_METRICS = {json.dumps({"final_balance": final_bal, "pnl": pnl, "pnl_pct": pnl_pct, "mdd": mdd, "trades_count": len(trade_events)})};
            window.SOVEREIGN_RANGE_BOXES = [];
            window.SOVEREIGN_STRUCTURAL_LINES = [];
            window.SOVEREIGN_GOVERNOR_HISTORY = [];
            
            window.updateHUD = function() {{
                const m = SOVEREIGN_METRICS;
                document.getElementById('hud-balance').innerText = '$' + m.final_balance.toLocaleString();
                document.getElementById('hud-status').innerText = 'PnL: ' + (m.pnl >= 0 ? '+' : '') + '$' + m.pnl.toFixed(2) + ' (' + m.pnl_pct.toFixed(2) + '%)';
                document.getElementById('hud-status').style.color = m.pnl >= 0 ? '#39ff14' : '#ff3131';
            }};

            window.injectSovereignWaves = function() {{
                const chart = sovereignInternalChart;
                if (!chart) return;
                const points = SOVEREIGN_SWINGS_DATA.map(s => ({{ timestamp: s.timestamp, value: s.price }}));
                chart.createOverlay({{ name: 'sovereignWaves', id: 'zigzag', points: points, extendData: SOVEREIGN_SWINGS_DATA, visible: true }});
            }};

            window.injectSovereignDecisions = function() {{
                const chart = sovereignInternalChart;
                if (!chart) return;
                const points = SOVEREIGN_TRADE_EVENTS.map(t => ({{ timestamp: t.timestamp, value: t.price }}));
                chart.createOverlay({{ name: 'sovereignDecisions', id: 'trades', points: points, extendData: SOVEREIGN_TRADE_EVENTS, visible: true }});
            }};
        """
        
        html_standalone = html_template.replace("<script>", f"<script>\n{standalone_datafeed}\n")
        html_standalone = html_standalone.replace("Sovereign Canvas Pro | كانفاس السيادة المحترف", f"🦁 5m Flashback | {datetime.now().strftime('%Y-%m-%d')}")
        
        # Save HTML
        reports_dir = os.path.join(project_root, "reports", "flashback")
        os.makedirs(reports_dir, exist_ok=True)
        output_path = os.path.join(reports_dir, f"bull_run_canvas_5m_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_standalone)
        print(f"\n📈 Standalone Canvas Ready: {os.path.abspath(output_path)}")

    # Final Summary
    print(f"\n💰 Final Metrics (5m):")
    print(f"   Equity: ${total_equity:.2f}")
    print(f"   PnL: ${pnl:.2f} ({pnl_pct:.2f}%)")
    print(f"   Trades: {len(trade_events)}")
    
    # Save Trade Ledger
    with open(os.path.join(project_root, "logs", "flashback_trades_5m.log"), 'w', encoding='utf-8') as f:
        for entry in trade_events: f.write(json.dumps(entry) + "\n")

    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(generate_bull_run_canvas())
