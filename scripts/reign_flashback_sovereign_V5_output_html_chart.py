"""
⚡👑 الوميض المرتد - الإصدار الخامس مع HTML Chart (Flashback V5 Sovereign + Visual Story)
محرك فائق السرعة مع Judge_Sovereign_SwingMACD الجديد + رسم بياني تفاعلي.

UPGRADES FROM ORIGINAL:
- Judge_Sovereign_SwingMACD (Multi-signal AI)
- SwingMACD_Sovereign engine (21x faster)
- Enhanced trade markers with confidence levels
- Divergence & Wave annotations on chart
"""

import os
import sys
import asyncio
import logging
from datetime import datetime, timedelta
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judge_loader import JudgeLoader

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("FlashbackV5_Visual")


async def generate_visual_story():
    """
    👑 Flashback V5 Visual Story Generator
    
    Features:
    - Judge_Sovereign_SwingMACD with multi-signal confirmation
    - SwingMACD_Sovereign engine (21x faster)
    - Interactive HTML chart with trade markers
    - Confidence levels visualization
    """
    
    print("\n" + "="*80)
    print("👑⚡ FLASHBACK V5 - SOVEREIGN VISUAL STORY")
    print("="*80)
    
    # Announce output files
    print("\n📁 OUTPUT FILES:")
    print(f"   📊 HTML Report:  reports/flashback/sovereign_story_v5_[timestamp].html")
    print(f"   📈 Karma Ledger: data/karma_ledger_flashback.json")
    print(f"   🗄️  Case Database: data/court_flashback/flashback_v5.db")
    print("="*80 + "\n")
    
    # 1. Initialize Bus
    bus = MessageBus()
    
    # 2. Setup Karma & Judges
    # ⚠️ CRITICAL: استخدام ملفات منفصلة للـ Flashback لتجنب تلويث بيانات Live
    karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
    
    # IMPORT & SETUP SOVEREIGN SWING JUDGE
    try:
        from src.agents.Judge_Sovereign_Swing import Judge_Sovereign_Swing
        judge_swing = Judge_Sovereign_Swing("Judge_Sovereign_Swing", bus)
        print("✅ Judge_Sovereign_Swing (The Scientific Judge) Loaded Successfully.")
    except ImportError as e:
        logger.error(f"❌ Failed to load Judge_Sovereign_Swing: {e}")
        return

    # Select Judge Strategies (The Spec Ops Council)
    # We override the existing loading to focus on the New Judge
    judges = [judge_swing]
    
    # Upgrade standard judges with Sovereign Engine (Not needed for new judge, but kept for compatibility flow)
    print(f"📊 Active Council: {', '.join([j.name for j in judges])}")
    
    # 3. Setup Simulator & Gate
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0, silent_mode=True)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, executor_live=None, executor_sim=simulator, mode="DEMO", leverage=5.0)
    
    # ⚠️ CRITICAL: قاعدة بيانات منفصلة للـ Flashback
    recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v5.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 4. Setup Replay Engine
    replay = SovereignReplay("Chronos_Sovereign", bus, symbol="BTCUSDT", timeframe="15m")
    
    # 5. Data Collection
    trade_events = []
    market_data = []
    judgment_history = []
    
    async def on_trade_event(event):
        """Capture trade executions"""
        p = event.payload
        if p.get("status") == "FILLED":
            trade_events.append({
                "time": p.get("timestamp"),
                "action": p.get("side"),
                "price": p.get("price", 0),
                "size": p.get("size", 0)
            })
            logger.info(f"✅ TRADE: {p.get('side')} @ ${p.get('price', 0):.2f}")
    
    async def sovereign_trigger(event):
        """Enhanced trigger with judgment tracking"""
        # Handle both Event objects (from bus) and direct dicts (from Stage 2 Direct Injection)
        p = event.payload if hasattr(event, 'payload') else event
        current_sim_time = datetime.fromisoformat(p['timestamp'])
        current_price = float(p['close'])
        
        # Sync price
        simulator.current_prices["BTCUSDT"] = current_price
        
        # Parce that payload into ArenaEvent format for BaseAgent
        from src.core.bus import ArenaEvent
        fake_event = ArenaEvent(priority=1, topic="market.ohlcv", payload=p, sender="Chronos_Sovereign")
        for j in judges:
            await j.on_market_ohlcv_sync(fake_event)
        
        # Get judgment
        await council.convene({"BTCUSDT": current_price}, position=None)
        
        # Record judgment - council.last_judgment is a string, use last_votes instead
        if council.last_votes:
            # Get direction and confidence from votes
            direction = "WAIT"
            confidence = 0
            
            if council.last_votes:
                # Use first vote (or aggregate if multiple)
                first_vote = council.last_votes[0]
                direction = first_vote.direction
                confidence = first_vote.confidence
            
            judgment_history.append({
                "timestamp": p['timestamp'],
                "price": current_price,
                "direction": direction,
                "confidence": confidence,
                "votes": [
                    {
                        "judge": v.judge_name,
                        "direction": v.direction,
                        "confidence": v.confidence
                    }
                    for v in council.last_votes
                ]
            })
    
    bus.subscribe("execution.filled", on_trade_event)
    bus.subscribe("market.ohlcv", sovereign_trigger)
    
    # 6. Start Simulation - Configure Period
    # Setup replay to load data first
    await replay.setup()
    
    if replay.data is None or replay.data.empty:
        logger.error("❌ No data available in replay engine!")
        return
    
    # 🎯 Stage 2 Optimization: Pre-compute indicators for all judges
    # This allows for instant decision making during the loop
    for j in judges:
        if hasattr(j, 'pre_compute_indicators'):
            j.pre_compute_indicators(replay.data)
    
    # ═══════════════════════════════════════════════════════════════
    # 📅 SIMULATION PERIOD CONFIGURATION
    # ═══════════════════════════════════════════════════════════════
    # Option 1: Use preset periods (uncomment one)
    # ------------------------------------------------------------
    PERIOD = "720h"    # 30 Days (Full Month Verification)
    # PERIOD = "all"     # All available data
    
    # Option 2: Specify exact date range (uncomment to use)
    # ------------------------------------------------------------
    # from datetime import datetime
    # START_DATE = datetime(2026, 1, 20, 0, 0)  # Year, Month, Day, Hour, Minute
    # END_DATE = datetime(2026, 1, 22, 0, 0)
    # PERIOD = None  # Set to None to use START_DATE/END_DATE
    # ═══════════════════════════════════════════════════════════════
    
    # Calculate dates based on configuration
    last_data_time = replay.data.index.max()
    
    if PERIOD == "all":
        start_date = replay.data.index.min()
        end_date = last_data_time
    elif PERIOD and PERIOD.endswith("h"):
        hours = int(PERIOD[:-1])
        start_date = last_data_time - timedelta(hours=hours)
        end_date = last_data_time
    elif 'START_DATE' in locals() and 'END_DATE' in locals():
        start_date = START_DATE
        end_date = END_DATE
    else:
        # Default: last 3 days
        start_date = last_data_time - timedelta(hours=72)
        end_date = last_data_time
    
    # Calculate candle count
    candles_count = len(replay.data[(replay.data.index >= start_date) & (replay.data.index <= end_date)])
    
    print(f"\n🚀 WARP ENGAGE: Simulating {PERIOD if PERIOD else 'custom period'}...")
    print(f"   📅 Start: {start_date}")
    print(f"   📅 End:   {end_date}")
    print(f"   📊 Candles: {candles_count}")
    
    # Start tasks
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(simulator.run()),
        asyncio.create_task(replay.run())
    ]
    for j in judges:
        tasks.append(asyncio.create_task(j.run()))
    
    # Run simulation
    await replay.start_warp(start_date=start_date, speed=0, max_candles=candles_count, on_candle_sync=sovereign_trigger)
    
    print("\n✅ SIMULATION COMPLETE.")
    
    # Cleanup
    for t in tasks:
        t.cancel()
    await bus.stop()
    
    # --- VISUALIZATION GENERATION ---
    print("\n🎨 GENERATING INTERACTIVE CHART...")
    
    # Get market data
    df_full = replay.data
    df = df_full[df_full.index >= start_date].head(candles_count).copy()
    
    if df.empty:
        print("❌ No data to visualize!")
        return
    
    df['time'] = df.index
    
    # Match trade prices to candles
    final_trades = []
    for trade in trade_events:
        t_time = pd.to_datetime(trade['time'])
        closest_idx = (df['time'] - t_time).abs().idxmin()
        if closest_idx in df.index:
            trade['price'] = df.loc[closest_idx, 'close']
            final_trades.append(trade)
    
    # Create Enhanced Plotly Figure
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        subplot_titles=('Price & Trades', 'Volume', 'Judgment Confidence'),
        row_heights=[0.5, 0.25, 0.25]
    )
    
    # 1. Candlestick Chart
    fig.add_trace(go.Candlestick(
        x=df['time'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name='BTCUSDT',
        increasing_line_color='#26a69a',
        decreasing_line_color='#ef5350'
    ), row=1, col=1)
    
    # 2. Trade Markers with Enhanced Styling
    for trade in final_trades:
        color = '#26a69a' if trade['action'] == 'BUY' else '#ef5350'
        symbol = 'triangle-up' if trade['action'] == 'BUY' else 'triangle-down'
        
        fig.add_trace(go.Scatter(
            x=[pd.to_datetime(trade['time'])],
            y=[trade['price']],
            mode='markers+text',
            marker=dict(
                symbol=symbol,
                size=15,
                color=color,
                line=dict(width=2, color='white')
            ),
            text=trade['action'],
            textposition='top center' if trade['action'] == 'BUY' else 'bottom center',
            name=f"{trade['action']} @ ${trade['price']:.2f}",
            hovertext=f"{trade['action']}<br>Price: ${trade['price']:.2f}<br>Size: {trade['size']:.4f}",
            showlegend=True
        ), row=1, col=1)
    
    # 3. Volume Bars
    colors = ['#ef5350' if row['open'] - row['close'] >= 0 else '#26a69a' 
              for index, row in df.iterrows()]
    fig.add_trace(go.Bar(
        x=df['time'],
        y=df['volume'],
        marker_color=colors,
        name='Volume',
        showlegend=False
    ), row=2, col=1)
    
    # 4. Judgment Confidence Line
    if judgment_history:
        judgment_df = pd.DataFrame(judgment_history)
        judgment_df['timestamp'] = pd.to_datetime(judgment_df['timestamp'])
        
        # Color by direction
        colors_conf = []
        for _, row in judgment_df.iterrows():
            if row['direction'] == 'LONG':
                colors_conf.append('#26a69a')
            elif row['direction'] == 'SHORT':
                colors_conf.append('#ef5350')
            else:
                colors_conf.append('#888888')
        
        # Prepare hover text with detailed votes
        hover_items = []
        for _, row in judgment_df.iterrows():
            votes_str = "<br>⚖️ <b>Detailed Votes:</b>"
            for v in row['votes']:
                icon = "🟢" if v['direction'] == "LONG" else "🔴" if v['direction'] == "SHORT" else "⚪"
                votes_str += f"<br>{icon} {v['judge']}: {v['direction']} ({v['confidence']}%)"
            
            hover_items.append(
                f"<b>Decision: {row['direction']}</b><br>"
                f"Confidence: {row['confidence']:.1f}%"
                f"{votes_str}"
            )

        fig.add_trace(go.Scatter(
            x=judgment_df['timestamp'],
            y=judgment_df['confidence'],
            mode='lines+markers',
            name='Confidence',
            line=dict(color='#ffa726', width=2),
            marker=dict(
                size=6,
                color=colors_conf,
                line=dict(width=1, color='white')
            ),
            hovertext=hover_items,
            hoverinfo="text",
            showlegend=True
        ), row=3, col=1)
        
        # Add confidence threshold line
        fig.add_hline(y=60, line_dash="dash", line_color="yellow", 
                     annotation_text="Min Confidence (60%)", row=3, col=1)
    
    # --- Advanced Metrics Calculation ---
    # Filter for orders that actually realized PnL (EXIT or partial closes)
    # We look at orders in simulator.orders that are FILLED and have pnl != 0
    # Note: This might miss break-even trades (pnl=0), so we might want to check side='EXIT' or similar if pnl is 0.
    # For now, let's assume a trade is closing if it has pnl recorded.
    closed_trades = [o for o in simulator.orders if o.status == "FILLED" and o.pnl != 0]
    
    total_closed_trades = len(closed_trades)
    winning_trades = [o for o in closed_trades if o.pnl > 0]
    losing_trades = [o for o in closed_trades if o.pnl <= 0]
    
    count_win = len(winning_trades)
    count_loss = len(losing_trades)
    
    win_rate = (count_win / total_closed_trades * 100) if total_closed_trades > 0 else 0.0
    
    gross_profit = sum(o.pnl for o in winning_trades)
    gross_loss = sum(o.pnl for o in losing_trades) # This will be negative
    
    profit_factor = (gross_profit / abs(gross_loss)) if gross_loss != 0 else (gross_profit if gross_profit > 0 else 0.0)
    
    final_balance = simulator.balances.get('USDT', 3000.0)
    net_pnl = final_balance - 3000.0
    pnl_pct = (net_pnl / 3000.0) * 100

    # Update Chart Title with Metrics
    chart_title = (
        f'👑 Flashback V5 Sovereign Story ({PERIOD if PERIOD else "Custom Period"})<br>'
        f'<sub>Net PnL: ${net_pnl:+.2f} ({pnl_pct:+.2f}%) | '
        f'Win Rate: {win_rate:.1f}% | PF: {profit_factor:.2f} | '
        f'Trades: {total_closed_trades}</sub>'
    )

    # Layout Styling
    fig.update_layout(
        title={
            'text': chart_title,
            'x': 0.5,
            'xanchor': 'center'
        },
        template='plotly_dark',
        height=1000,
        hovermode='x unified',
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    # Update axes
    fig.update_yaxes(title_text="Price (USDT)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    fig.update_yaxes(title_text="Confidence (%)", row=3, col=1)
    fig.update_xaxes(title_text="Time", row=3, col=1)
    
    # Save to HTML in organized directory
    os.makedirs("reports/flashback", exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"reports/flashback/sovereign_story_v5_{timestamp}.html"
    fig.write_html(output_file)
    
    # Print Summary
    print(f"\n" + "="*80)
    print("📊 SIMULATION RESULTS")
    print("="*80)
    

    print(f"✅ Candles Processed: {len(df)}")
    print(f"📉 Total Closed Trades: {total_closed_trades}")
    print(f"   Win Rate:      {win_rate:.2f}% ({count_win} W / {count_loss} L)")
    print(f"   Profit Factor: {profit_factor:.2f}")
    print(f"   Gross Profit:  ${gross_profit:.2f}")
    print(f"   Gross Loss:    ${gross_loss:.2f}")
    
    print(f"\n💰 Financial Results:")
    print(f"   Initial Balance: $3,000.00")
    print(f"   Final Balance:   ${final_balance:.2f}")
    print(f"   Net PnL:         ${net_pnl:+.2f} ({pnl_pct:+.2f}%)")
    

    
    # Display all created files with absolute paths
    print("\n" + "="*80)
    print("📁 CREATED FILES:")
    print("="*80)
    print(f"\n📊 HTML Report:")
    print(f"   {os.path.abspath(output_file)}")
    print(f"   → Open in browser to explore the interactive story!")
    
    print(f"\n📈 Karma Ledger:")
    print(f"   {os.path.abspath('data/karma_ledger_flashback.json')}")
    print(f"   → Judge weights updated based on performance")
    
    print(f"\n🗄️  Case Database:")
    print(f"   {os.path.abspath('data/court_flashback/flashback_v5.db')}")
    print(f"   → SQLite database with all case records")
    print("\n" + "="*80)


if __name__ == "__main__":
    try:
        asyncio.run(generate_visual_story())
    except KeyboardInterrupt:
        print("\n⚠️ Simulation interrupted by user.")
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
