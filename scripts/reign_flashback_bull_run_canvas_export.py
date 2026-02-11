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
from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(name)s | %(levelname)s | %(message)s')
logger = logging.getLogger("BullRun_Canvas_Export")

async def generate_bull_run_canvas():
    print("\n" + "="*80)
    print("📈🚀 BULL RUN CANVAS EXPORT - STANDALONE HTML GENERATOR")
    print("="*80)

    # 1. Infrastructure
    bus = MessageBus()
    karma = KarmaLedger(storage_path="data/karma_ledger_bull_run_canvas.json")
    
    # 2. Judges Selection
    # نحن نستخدم القاضي TheTrueValue وحده لهذا الباك تست
    the_true_value = Judge_TheTrueValue("TheTrueValue", bus)
    judges = [the_true_value]
    the_true_value.weight = 100.0  # القاضي الوحيد المسيطر
    
    # Council & Infrastructure
    simulator = SovereignExchange("Simulator", bus, initial_balance=5000.0, silent_mode=True)
    await simulator.reset(initial_usdt=5000.0)
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=5.0)
    
    # Storage
    recorder = JudicialRecorderDB(db_path="data/court_flashback/audit_bull_run_canvas.db")
    council = CouncilSession(judges, None, karma, bus=bus, recorder=recorder)
    
    # 4. Data Loading & Resampling
    symbol = "BTCUSDT"
    timeframe = "15m"
    
    print("🔄 Loading 5m data and resampling to 15m...")
    df_raw = pd.read_parquet('data/parquet_db/BTCUSDT_5m.parquet')
    if 'timestamp' in df_raw.columns:
        df_raw['timestamp'] = pd.to_datetime(df_raw['timestamp'])
        df_raw.set_index('timestamp', inplace=True)
    
    df_15m = df_raw.resample('15min').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum'
    }).dropna()
    
    # 🎯 Define Bull Window
    start_ts = df_raw.index[2772]
    end_ts = df_raw.index[3272]
    
    # Pre-warm data (Historical memory for judges)
    warmup_df = df_15m[df_15m.index < start_ts].tail(300)
    # Focus data (Strict range for Charting)
    focus_df = df_15m[(df_15m.index >= start_ts) & (df_15m.index < end_ts)]
    
    print(f"🔹 Bull Run Period: {start_ts} to {end_ts}")
    print(f"📊 Analyzing {len(focus_df)} candles for the story.")

    # Visual Tracking
    trade_events = []
    judgment_history = []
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
        
        # Record for Chart
        votes_count = len(council.last_votes) if hasattr(council, 'last_votes') else -1
        if votes_count > 0:
            from src.court2.mizan import decide
            direction, confidence, sc = decide(council.last_votes)
            
            # Update simulator price so Market Orders work
            simulator.current_prices[symbol] = price
            
            # Record judgment for report
            judgment_history.append({
                "timestamp": ts_ms,
                "price": price,
                "direction": direction,
                "confidence": confidence * 100,
                "votes": [{"judge": v.judge_id, "direction": v.decision, "confidence": v.confidence * 100, "reason": v.justification} for v in council.last_votes]
            })

            if direction in ["BUY", "SELL"] and confidence >= 0.01:
                # Calculate Qty: 20% of capital with 5x leverage
                equity = simulator.get_total_equity()
                leveraged_usdt = equity * 0.2 * 5.0
                qty = leveraged_usdt / price
                
                print(f"   [COUNCIL] Verdict: {direction} | Qty: {qty:.4f} @ {price}")

                # Direct order through bus (simulating gate bypass)
                await bus.publish("trade.execute_order", {
                    "symbol": symbol,
                    "side": "LONG" if direction == "BUY" else "SHORT",
                    "type": "MARKET",
                    "amount": qty,
                    "timestamp": ts_ms # Pass our backtest TS
                }, "BacktestRunner")
                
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
    for ts, row in tqdm(focus_df.iterrows(), total=len(focus_df)):
        payload = {
            "symbol": symbol, "timeframe": timeframe, "timestamp": ts.isoformat(),
            "open": row['open'], "high": row['high'], "low": row['low'], 
            "close": row['close'], "volume": row['volume']
        }
        await sovereign_trigger(payload)

    print("\n✅ SIMULATION COMPLETE. GENERATING STANDALONE HTML...")
    
    # 7. PREPARE DATA FOR EXPORT
    # Convert focus_df to KLineCharts format
    candle_data = []
    for ts, row in focus_df.iterrows():
        candle_data.append({
            "timestamp": int(ts.timestamp() * 1000),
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
    
    # 7.5 CALCULATE ZIGZAG (Swing Points) for export
    print("🧬 Calculating ZigZag (Swing Points) for export...")
    engine = SwingMACD_Vector()
    swing_results = engine.calculate(focus_df)
    swings_data = []
    for s in swing_results:
        if s.get('swing_type'):
            swings_data.append({
                "timestamp": int(pd.to_datetime(s.get('timestamp')).timestamp() * 1000),
                "price": float(s.get('price_at_swing')),
                "type": "HIGH" if s.get('swing_type') == "High Swing" else "LOW",
                "label": "H" if s.get('swing_type') == "High Swing" else "L",
                "color": "#ff3131" if s.get('swing_type') == "High Swing" else "#39ff14"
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
        
        // --- OVERRIDE SYSTEM FUNCTIONS (v10 STANDALONE FIX) ---
        window.updateHUD = function() {
            const m = SOVEREIGN_METRICS;
            document.getElementById('hud-balance').innerText = '$' + m.final_balance.toLocaleString();
            document.getElementById('hud-price').innerText = 'BACKTEST';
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
        };

        window.injectSovereignDecisions = function() {
            const chart = sovereignInternalChart;
            if (!chart || !SOVEREIGN_TRADE_EVENTS.length) return;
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
    standalone_datafeed = standalone_datafeed.replace("{METRICS}", json.dumps({
        "initial_balance": 5000.0,
        "final_balance": final_bal,
        "total_equity": total_equity,
        "pnl": pnl,
        "pnl_pct": pnl_pct,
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
    
    # 11. SAVE STANDALONE HTML
    os.makedirs("reports/flashback", exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = f"reports/flashback/bull_run_canvas_{ts}.html"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_standalone)
    
    print(f"\n📈 Standalone Canvas Ready: {os.path.abspath(output_path)}")
    print(f"💰 Final Metrics:")
    print(f"   Initial Balance: $5,000.00")
    print(f"   Final Equity: ${total_equity:.2f}")
    print(f"   PnL: ${pnl:+.2f} ({pnl_pct:+.2f}%)")
    print(f"   Trades Executed: {len(trade_events)}")
    
    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(generate_bull_run_canvas())
