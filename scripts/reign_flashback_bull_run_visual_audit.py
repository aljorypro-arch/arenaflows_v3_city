"""
⚡📈 الوميض المرتد السيادي - تدقيق الصعود (Bull Run Visual Audit)
محرك تدقيق العهد الجديد لاختبار الأداء في ترند صاعد قوي.
المكان: BTCUSDT (فبراير 2026)
النتائج المتوقعة: حصد أرباح الصعود مع تقليل المخاطر.
"""

import os
import sys
import asyncio
import logging
from datetime import datetime, timedelta
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from tqdm import tqdm

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court2.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judge_loader import JudgeLoader
from src.court2.judges.trend import Judge_Trend
from src.court2.judges.market_maker import Judge_MarketMaker
from src.court2.data_warehouse import warehouse

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(name)s | %(levelname)s | %(message)s')
logger = logging.getLogger("BullRun_Audit")

async def generate_bull_run_story():
    print("\n" + "="*80)
    print("📈🚀 BULL RUN AUDIT - SOVEREIGN NEW ERA (VISUAL)")
    print("="*80)

    # 1. Infrastructure
    bus = MessageBus()
    karma = KarmaLedger(storage_path="data/karma_ledger_bull_run.json")
    
    # 2. Judges Selection
    strategies_path = os.path.join(os.path.dirname(__file__), "..", "src", "strategies", "active")
    plugin_judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    primary_judge = next((j for j in plugin_judges if j.name == "Judge_Sovereign_SwingMACD"), None)
    if not primary_judge:
        print("❌ Judge_Sovereign_SwingMACD not found!")
        return

    judges = [
        primary_judge,
        Judge_Trend(weight=3.0), # تقليل الوزن لكسر الاحتكار
        Judge_MarketMaker(weight=2.0)
    ]
    
    # تعيين وزن القاضي الأساسي ليكون الأعلى (The Supreme Judge)
    primary_judge.weight = 10.0
    
    # 3. Simulator & Gate
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0, silent_mode=True)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=5.0)
    
    # Storage
    recorder = JudicialRecorderDB(db_path="data/court_flashback/audit_bull_run_visual.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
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
    
    # 🎯 Define Bull Window (approx indices converted to 15m)
    # We found a 5m bull run at indices 2772-3272.
    # We want to focus on that area in 15m.
    start_ts = df_raw.index[2772]
    end_ts = df_raw.index[3272]
    
    # Pre-warm data (100 candles of 15m before start)
    warmup_df = df_15m[df_15m.index < start_ts].tail(100)
    # Focus data (The Bull Run)
    focus_df = df_15m[(df_15m.index >= start_ts) & (df_15m.index <= end_ts)]
    
    print(f"🔹 Bull Run Period: {start_ts} to {end_ts}")
    print(f"📊 Analyzing {len(focus_df)} candles for the story.")

    # Visual Tracking
    trade_events = []
    judgment_history = []
    
    async def on_trade_event(event):
        p = event.payload
        if p.get("status") in ["FILLED", "PARTIALLY_FILLED"]:
            trade_events.append({
                "time": p.get("timestamp"),
                "action": p.get("side"),
                "price": float(p.get("price", 0)),
                "size": float(p.get("size", 0))
            })

    async def sovereign_trigger(payload):
        warehouse.update_candle(payload)
        price = float(payload['close'])
        simulator.current_prices[symbol] = price
        
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_Bull")
        
        # Update Plugin Judge specifically
        if fusion_judge:
             await fusion_judge.on_market_data(event)
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)
        
        await council.convene({symbol: price}, position=None)
        
        # Record for Chart
        if hasattr(council, 'last_votes') and council.last_votes:
            from src.court2.mizan import decide
            direction, confidence, sc = decide(council.last_votes)
            
            judgment_history.append({
                "timestamp": payload['timestamp'],
                "price": price,
                "direction": direction,
                "confidence": confidence * 100,
                "votes": [
                    {"judge": v.judge_id, "direction": v.decision, "confidence": v.confidence * 100, "reason": v.justification}
                    for v in council.last_votes
                ]
            })

    bus.subscribe("execution.filled", on_trade_event)

    # 🧬 Warming up Warehouse
    print(f"🧬 Warming up Warehouse with {len(warmup_df)} prior candles...")
    for ts, row in warmup_df.iterrows():
        payload = {
            "symbol": symbol, "timeframe": timeframe, "timestamp": ts.isoformat(),
            "open": row['open'], "high": row['high'], "low": row['low'], 
            "close": row['close'], "volume": row['volume']
        }
        warehouse.update_candle(payload)
        # Fast sync for warmup
        ev = type("Event", (object,), {"payload": payload})
        if fusion_judge: await fusion_judge.on_market_data(ev)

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

    print("\n✅ SIMULATION COMPLETE. GENERATING CHART...")
    
    # 7. VISUALIZATION
    df_plot = focus_df.copy()
    df_plot['time'] = df_plot.index
    
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        subplot_titles=('Bull Run Price & Trades', 'Volume', 'Council Confidence'),
        row_heights=[0.5, 0.2, 0.3]
    )
    
    fig.add_trace(go.Candlestick(
        x=df_plot['time'], open=df_plot['open'], high=df_plot['high'], low=df_plot['low'], close=df_plot['close'],
        name='BTCUSDT', increasing_line_color='#26a69a', decreasing_line_color='#ef5350'
    ), row=1, col=1)
    
    for trade in trade_events:
        t_time = pd.to_datetime(trade['time'])
        color = '#26a69a' if trade['action'] in ['BUY', 'LONG'] else '#ef5350'
        symbol_icon = 'triangle-up' if trade['action'] in ['BUY', 'LONG'] else 'triangle-down'
        
        fig.add_trace(go.Scatter(
            x=[t_time], y=[trade['price']], mode='markers+text',
            marker=dict(symbol=symbol_icon, size=15, color=color, line=dict(width=2, color='white')),
            text=trade['action'], textposition='top center' if trade['action'] in ['BUY', 'LONG'] else 'bottom center',
            name=f"Trade: {trade['action']}", showlegend=False
        ), row=1, col=1)

    v_colors = ['#ef5350' if r['open'] > r['close'] else '#26a69a' for _, r in df_plot.iterrows()]
    fig.add_trace(go.Bar(x=df_plot['time'], y=df_plot['volume'], marker_color=v_colors, name='Volume', showlegend=False), row=2, col=1)

    if judgment_history:
        j_df = pd.DataFrame(judgment_history)
        j_df['timestamp'] = pd.to_datetime(j_df['timestamp'])
        
        hover_items = []
        for _, row in j_df.iterrows():
            reason_str = "⚖️ <b>Council Votes:</b>"
            for v in row['votes']:
                icon = "🟢" if v['direction'] == "BUY" else "🔴" if v['direction'] == "SELL" else "⚪"
                reason_str += f"<br>{icon} {v['judge']}: {v['direction']} ({v['confidence']:.0f}%)"
                if v['reason']: reason_str += f"<br>   <i>{v['reason'][:50]}...</i>"
            
            hover_items.append(f"<b>Decree: {row['direction']}</b><br>Score: {row['confidence']:.1f}%<br>{reason_str}")

        fig.add_trace(go.Scatter(
            x=j_df['timestamp'], y=j_df['confidence'], mode='lines+markers',
            name='Confidence', line=dict(color='#ffa726', width=2),
            marker=dict(size=4, color='#ffa726'),
            hovertext=hover_items, hoverinfo="text"
        ), row=3, col=1)
        
        fig.add_hline(y=70, line_dash="dash", line_color="rgba(255,255,255,0.3)", annotation_text="Min Confidence (70%)", row=3, col=1)

    final_bal = simulator.balances.get('USDT', 3000.0)
    pnl = final_bal - 3000.0
    pnl_pct = (pnl / 3000.0) * 100
    
    chart_title = (
        f'📈🚀 Sovereign Bull Run Audit (New Era)<br>'
        f'<sub>Yield: ${pnl:+.2f} ({pnl_pct:+.2f}%) | Initial: $3,000 | Final: ${final_bal:.2f}</sub>'
    )

    fig.update_layout(title={'text': chart_title, 'x': 0.5}, template='plotly_dark', height=900, hovermode='x unified')
    
    os.makedirs("reports/flashback", exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = f"reports/flashback/bull_run_visual_audit_{ts}.html"
    fig.write_html(output_path)
    
    print(f"\n📈 Bull Run Audit Ready: {os.path.abspath(output_path)}")
    
    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(generate_bull_run_story())
