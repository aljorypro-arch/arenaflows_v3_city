"""
⚡👑 الوميض المرتد السيادي - الإصدار الخامس (Sovereign Flashback V5 + Visual Story)
محرك تدقيق العهد الجديد مع تقارير بصرية تفاعلية.

هذا السكربت تم تعديله ليعمل مع Council V2 والقضاة: 
[Judge_Sovereign_Fusion, Judge_Trend, Judge_MarketMaker]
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
logger = logging.getLogger("FlashbackV5_Sovereign")

async def generate_sovereign_story():
    print("\n" + "="*80)
    print("👑⚡ FLASHBACK V5 - SOVEREIGN NEW ERA AUDIT (VISUAL)")
    print("="*80)

    # 1. Infrastructure
    bus = MessageBus()
    karma = KarmaLedger(storage_path="data/karma_ledger_flashback_visual.json")
    
    # 2. Judges Selection (The Wisdom Council)
    strategies_path = os.path.join(os.path.dirname(__file__), "..", "src", "strategies", "active")
    plugin_judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    primary_judge = next((j for j in plugin_judges if j.name == "Judge_Sovereign_SwingMACD"), None)
    if not primary_judge:
        print("❌ Judge_Sovereign_SwingMACD not found!")
        return

    judges = [
        primary_judge,
        Judge_Trend(weight=4.5),
        Judge_MarketMaker(weight=3.5)
    ]

    
    print(f"⚔️ Council V2 Activated: {[getattr(j, 'name', 'CoreJudge') for j in judges]}")

    # 3. Simulator & Gate
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0, silent_mode=True)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=5.0)
    
    # Storage
    recorder = JudicialRecorderDB(db_path="data/court_flashback/audit_v5_visual_new_era.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 4. Replay Engine
    symbol = "BTCUSDT"
    timeframe = "5m"
    replay = SovereignReplay("Chronos_Sovereign", bus, symbol=symbol, timeframe=timeframe)
    
    # 5. Visual Tracking Data
    trade_events = []
    judgment_history = []
    
    async def on_trade_event(event):
        p = event.payload
        if p.get("status") in ["FILLED", "PARTIALLY_FILLED"]:
            trade_events.append({
                "time": p.get("timestamp"),
                "action": p.get("side"),
                "price": p.get("price", 0),
                "size": p.get("amount", 0) # استخدام المسمى الصحيح للكمية في المحاكي
            })

    async def sovereign_trigger(payload):
        # 1. Update Context
        warehouse.update_candle(payload)
        price = float(payload['close'])
        simulator.current_prices[symbol] = price
        
        # 2. Sync Logic
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_Visual")
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)
        
        # 3. Convene Council
        await council.convene({symbol: price}, position=None)
        
        # 4. Record for Chart
        if hasattr(council, 'last_votes') and council.last_votes:
            # Council V2 Verdict extraction
            from src.court2.mizan import decide
            direction, confidence, _ = decide(council.last_votes)
            
            judgment_history.append({
                "timestamp": payload['timestamp'],
                "price": price,
                "direction": direction,
                "confidence": confidence * 100, # Chart likes 0-100
                "votes": [
                    {"judge": v.judge_id, "direction": v.decision, "confidence": v.confidence * 100, "reason": v.justification}
                    for v in council.last_votes
                ]
            })

    bus.subscribe("trade.order_status", on_trade_event)

    # 6. Execute Simulation
    await replay.setup()
    if replay.data is None or replay.data.empty:
        print("❌ Data not found.")
        return

    for j in judges:
        if hasattr(j, 'pre_compute_indicators'):
            j.pre_compute_indicators(replay.data)

    start_date = datetime.now() - timedelta(days=2) # 48 hours for a clear story
    
    # 🎯 STAGE 3: Pre-loading Warmup Data
    # محركات SwingMACD المتطورة تحتاج لـ 50 شمعة على الأقل للبدء.
    # سنقوم بشحن المستودع بـ 100 شمعة تسبق تاريخ البدء.
    warmup_df = replay.data[replay.data.index < start_date].tail(100)
    if not warmup_df.empty:
        print(f"🧬 Warming up Warehouse with {len(warmup_df)} prior candles...")
        for ts, row in warmup_df.iterrows():
            payload = {
                "symbol": symbol, "timeframe": timeframe, "timestamp": ts.isoformat(),
                "open": row['open'], "high": row['high'], "low": row['low'], 
                "close": row['close'], "volume": row['volume']
            }
            warehouse.update_candle(payload)
    
    max_candles = 600
    
    print(f"\n🚀 WARP ENGAGE:")
    print(f"   📅 Period: Last 48h ({start_date})")
    print(f"   📊 Max Candles: {max_candles}")

    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(simulator.run())
    ]
    for j in judges:
        if hasattr(j, 'run'): tasks.append(asyncio.create_task(j.run()))

    await replay.start_warp(start_date=start_date, speed=0, max_candles=max_candles, on_candle_sync=sovereign_trigger)
    
    print("\n✅ SIMULATION COMPLETE. GENERATING CHART...")
    
    # 7. VISUALIZATION
    df_full = replay.data
    df = df_full[df_full.index >= start_date].head(max_candles).copy()
    df['time'] = df.index
    
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        subplot_titles=('Price & Sovereign Trades', 'Volume', 'Council Confidence'),
        row_heights=[0.5, 0.2, 0.3]
    )
    
    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df['time'], open=df['open'], high=df['high'], low=df['low'], close=df['close'],
        name='BTCUSDT', increasing_line_color='#26a69a', decreasing_line_color='#ef5350'
    ), row=1, col=1)
    
    # Trade Markers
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

    # Volume
    v_colors = ['#ef5350' if r['open'] > r['close'] else '#26a69a' for _, r in df.iterrows()]
    fig.add_trace(go.Bar(x=df['time'], y=df['volume'], marker_color=v_colors, name='Volume', showlegend=False), row=2, col=1)

    # Confidence & Reason Tooltips
    if judgment_history:
        j_df = pd.DataFrame(judgment_history)
        j_df['timestamp'] = pd.to_datetime(j_df['timestamp'])
        
        hover_items = []
        for _, row in j_df.iterrows():
            reason_str = "⚖️ <b>Sovereign Votes:</b>"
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

    # PnL & Stats
    final_bal = simulator.balances.get('USDT', 3000.0)
    pnl = final_bal - 3000.0
    pnl_pct = (pnl / 3000.0) * 100
    
    chart_title = (
        f'👑 Flashback V5 Sovereign Audit (New Era)<br>'
        f'<sub>Yield: ${pnl:+.2f} ({pnl_pct:+.2f}%) | Initial: $3,000 | Current: ${final_bal:.2f}</sub>'
    )

    fig.update_layout(title={'text': chart_title, 'x': 0.5}, template='plotly_dark', height=1000, hovermode='x unified')
    
    os.makedirs("reports/flashback", exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = f"reports/flashback/sovereign_visual_audit_{ts}.html"
    fig.write_html(output_path)
    
    print(f"\n📈 Visual Audit Ready: {os.path.abspath(output_path)}")
    
    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(generate_sovereign_story())
