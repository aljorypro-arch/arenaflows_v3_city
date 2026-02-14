"""
⚡👑 الوميض المرتد التاريخي - انهيار كورونا (Corona Crash Visual Audit)
محرك تدقيق العهد الجديد في أقسى الظروف التاريخية (مارس 2020).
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
logger = logging.getLogger("Flashback_Corona")

async def generate_corona_story():
    print("\n" + "="*80)
    print("👑⚡ FLASHBACK - CORONA CRASH 2020 AUDIT (VISUAL)")
    print("="*80)

    # 1. Infrastructure
    bus = MessageBus()
    karma = KarmaLedger(storage_path="data/karma_ledger_corona.json")
    
    # 2. Judges Selection
    from src.strategies.active.Judge_Occurrence import Strategy_Judge_Occurrence
    from src.strategies.active.Judge_Occurrence_V2 import Strategy_Judge_Occurrence_V2
    from src.strategies.active.Judge_Occurrence_V3_Adaptive import Strategy_Judge_Occurrence_V3_Adaptive
    
    
    # استخدام V2 المحسن
    judge_agent = Strategy_Judge_Occurrence_V3_Adaptive("Judge_OS", bus)
    await judge_agent.setup()
    judge_agent.weight = 10.0
    judges = [judge_agent]
    
    print(f"⚔️ Council V2 Activated for Historical Audit: {[getattr(j, 'name', 'CoreJudge') for j in judges]}")

    # 3. Simulator & Gate
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0, silent_mode=True)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=5.0)
    
    # Storage
    recorder = JudicialRecorderDB(db_path="data/court_flashback/audit_corona_2020.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 4. Replay Engine with CUSTOM DATA
    symbol = "BTCUSDT"
    timeframe = "5m"
    replay = SovereignReplay("Chronos_Corona", bus, symbol=symbol, timeframe=timeframe)
    
    # تحميل بيانات كورونا يدوياً
    corona_data_path = "data/parquet_db/BTCUSDT_5m_corona.parquet"
    if not os.path.exists(corona_data_path):
        print(f"❌ Corona data file not found: {corona_data_path}")
        return
        
    print(f"📂 Loading Historical Corona Data: {corona_data_path}")
    replay.data = pd.read_parquet(corona_data_path)
    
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
                "size": p.get("size", 0)
            })

    async def sovereign_trigger(payload):
        warehouse.update_candle(payload)
        price = float(payload['close'])
        simulator.current_prices[symbol] = price
        
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos_Corona")
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)
        
        await council.convene({symbol: price}, position=None)
        
        if hasattr(council, 'last_votes') and council.last_votes:
            from src.court2.mizan import decide
            direction, confidence, _ = decide(council.last_votes)
            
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

    bus.subscribe("trade.order_status", on_trade_event)

    # 6. Execute Simulation
    for j in judges:
        if hasattr(j, 'pre_compute_indicators'):
            j.pre_compute_indicators(replay.data)

    # 🎯 STAGE 3: Pre-loading Warmup Data (Sovereign Essential)
    # نأخذ أول 100 شمعة من الملف التاريخي لشحن المستودع
    warmup_df = replay.data.head(100)
    print(f"🧬 Warming up Warehouse with {len(warmup_df)} corona candles...")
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
        for j in list(judges):
            if hasattr(j, 'on_market_ohlcv_sync'):
                await j.on_market_ohlcv_sync(event)

    # نبدأ المحاكاة الفعلية من بعد الـ 100 شمعة الأولى
    start_date = replay.data.index[100]
    max_candles = len(replay.data) - 100
    
    print(f"\n🚀 WARP ENGAGE (CORONA CRASH):")
    print(f"   📅 Actual Start: {start_date}")
    print(f"   📊 Simulation Candles: {max_candles}")

    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(simulator.run())
    ]
    for j in judges:
        if hasattr(j, 'run'): tasks.append(asyncio.create_task(j.run()))

    # لا نحتاج لـ Warmup هنا لأننا سنمر بكل البيانات مرتبة من البداية
    await replay.start_warp(start_date=start_date, speed=0, max_candles=max_candles, on_candle_sync=sovereign_trigger)
    
    print("\n✅ SIMULATION COMPLETE. GENERATING CHART...")
    
    # 7. VISUALIZATION
    df = replay.data.copy()
    df['time'] = df.index
    
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        subplot_titles=('Corona Crash Price & Sovereign Analysis', 'Volume', 'Council Confidence'),
        row_heights=[0.5, 0.2, 0.3]
    )
    
    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df['time'], open=df['open'], high=df['high'], low=df['low'], close=df['close'],
        name='BTCUSDT (MAR 2020)', increasing_line_color='#26a69a', decreasing_line_color='#ef5350'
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

    # Confidence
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
            x=j_df['timestamp'], y=j_df['confidence'], mode='lines',
            name='Confidence', line=dict(color='#ffa726', width=1),
            hovertext=hover_items, hoverinfo="text"
        ), row=3, col=1)

    # Layout
    final_bal = simulator.balances.get('USDT', 3000.0)
    pnl = final_bal - 3000.0
    pnl_pct = (pnl / 3000.0) * 100
    
    chart_title = (
        f'👑 FLASHBACK: Corona Crash 2020 - Sovereign New Era Logic<br>'
        f'<sub>Yield: ${pnl:+.2f} ({pnl_pct:+.2f}%) | Initial: $3,000 | Final: ${final_bal:.2f}</sub>'
    )

    fig.update_layout(title={'text': chart_title, 'x': 0.5}, template='plotly_dark', height=1000, hovermode='x unified')
    
    os.makedirs("reports/flashback", exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = f"reports/flashback/sovereign_corona_crash_audit_{ts}.html"
    fig.write_html(output_path)
    
    print(f"\n📈 Visual Audit Ready: {os.path.abspath(output_path)}")
    
    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(generate_corona_story())
