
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

from src.core.bus import MessageBus
from src.core.config import COURT_LENIENCY

# Core & Court
from src.court.kernel import CourtKernel
from src.court.meta_judge import MetaJudge

# Intelligence
from src.intelligence.trust_engine import TrustEngine
from src.intelligence.weight_coordinator import WeightCoordinator
from src.court.governor import SovereignGovernor

# Agents & Judges
from src.agents.chronos import ChronosGate
from src.agents.wave_judge import WaveJudge
from src.agents.replay_agent_v2 import SovereignReplay

# Strategies
from src.strategies.SovereignHunterAccumulator import Strategy_SovereignHunterAccumulator
from src.strategies.SovereignHunterAI import Strategy_SovereignHunterAI

# Logging Setup
logging.basicConfig(level=logging.ERROR) # Silence logs for cleaner output
logger = logging.getLogger("Sovereign.VisualStory")

async def generate_visual_story():
    """
    تشغيل كبسولة الزمن: محاكاة 3 ساعات وإنتاج قصة مرئية.
    """
    print("\n" + "="*60)
    print("🎨 SOVEREIGN ARTIST: PAINTING THE STORY")
    print("="*60 + "\n")

    # 1. Force Leniency Mode (Critical for Shadow Bypass)
    COURT_LENIENCY.ENABLED = False
    COURT_LENIENCY.SHADOW_EXECUTION = False
    print("🔧 System Configuration: Court Leniency [DISABLED] | Real Execution Mode")

    # 2. Initialize Bus
    bus = MessageBus()
    bus_task = asyncio.create_task(bus.start())

    # 3. Deploy The Court
    kernel = CourtKernel("CourtKernel", bus)
    meta_judge = MetaJudge("MetaJudge", bus)

    # 4. Deploy Intelligence Layer
    trust = TrustEngine("TrustEngine", bus)
    coordinator = WeightCoordinator("WeightCoordinator", bus)
    governor = SovereignGovernor("Governor", bus)

    # 5. Deploy The Judges
    chronos = ChronosGate("Chronos", bus)
    wave = WaveJudge("WaveJudge", bus)
    
    # ⚖️ SOVEREIGN DECREE: Promote WaveJudge to Supreme Authority
    kernel.mizan.judge_registry = {"WaveJudge": 1.0, "Chronos": 0.0} 
    kernel.mizan.scores = {"WaveJudge": 100.0}

    # 6. Deploy The Strategies
    strategies = [
        Strategy_SovereignHunterAccumulator("HunterAccum", bus),
        Strategy_SovereignHunterAI("HunterAI", bus)
    ]

    # 7. Deploy The Time Lord (Replay Agent)
    replay = SovereignReplay("ReplayEngine", bus, symbol="BTCUSDT", timeframe="5m")
    
    # 8. Setup All Agents
    agents = [kernel, meta_judge, trust, coordinator, governor, chronos, wave, replay] + strategies
    
    print("🏗️  Bootstrapping Agents...")
    for agent in agents:
        await agent.setup()
        if hasattr(agent, "simulation_mode"):
            agent.simulation_mode = True

    # 9. Data Collection for Visualization
    trade_events = []
    market_data = []

    async def on_mandate(event):
        p = event.payload
        if p.get("status") == "APPROVED":
            trade_events.append({
                "time": p.get("timestamp"),
                "action": p.get("verdict", {}).get("action"),
                "hunter": p.get("hunter"),
                "price": 0 # Will be filled later matching timestamp
            })
            print(f"✅ RECORDED: {p.get('hunter')} -> {p.get('verdict', {}).get('action')}")

    bus.subscribe("court.mandate", on_mandate)

    # 10. Start Simulation (Flashback)
    # 6 Hours to match the successful simulation
    hours_back = 6
    candles_count = hours_back * 60
    
    print(f"\n🚀 WARP ENGAGE: Simulating last {hours_back} hours ({candles_count} candles)...")
    
    # Calculate start date based on the DATA, not system time
    # This ensures we see the latest available story in the file
    last_data_time = replay.data.index.max()
    start_date = last_data_time - timedelta(hours=hours_back)
    
    print(f"\n🚀 WARP ENGAGE: Simulating last {hours_back} hours relative to data (End: {last_data_time})...")
    await replay.start_warp(start_date=start_date, speed=50, max_candles=candles_count)

    print("\n✅ DATA COLLECTION COMPLETE.")
    await bus.stop()

    # --- VISUALIZATION GENERATION ---
    print("\n🎨 GENERATING CHART...")
    
    # DIRECT DATA ACCESS: Get the actual dataframe used in replay
    # This guarantees we have the exact market data the courts saw
    df_full = replay.data
    # Filter for the simulation window + a bit of buffer
    df = df_full[df_full.index >= start_date].head(candles_count).copy()
    
    if df.empty:
        print("❌ EDGE CASE: Replay data was empty.")
        return

    # Reset index to make 'time' a column for Plotly
    df['time'] = df.index
    market_data = df.to_dict('records') # Only needed if we want list of dicts, but DF is better

    
    # Match Trade Prices
    final_trades = []
    for trade in trade_events:
        t_time = pd.to_datetime(trade['time'])
        # Find closest candle
        closest_idx = (df['time'] - t_time).abs().idxmin()
        candle_price = df.loc[closest_idx, 'close']
        trade['price'] = candle_price
        final_trades.append(trade)

    # Create Plotly Figure
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.03, subplot_titles=('Price & Trades', 'Volume'), 
                        row_width=[0.2, 0.7])

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df['time'],
        open=df['open'], high=df['high'],
        low=df['low'], close=df['close'],
        name='BTCUSDT'
    ), row=1, col=1)

    # Trades Markers
    for trade in final_trades:
        color = 'green' if trade['action'] == 'BUY' else 'red'
        symbol = 'triangle-up' if trade['action'] == 'BUY' else 'triangle-down'
        
        fig.add_trace(go.Scatter(
            x=[pd.to_datetime(trade['time'])],
            y=[trade['price']],
            mode='markers',
            marker=dict(symbol=symbol, size=12, color=color, line=dict(width=2, color='white')),
            name=f"{trade['action']} ({trade['hunter']})",
            hovertext=f"{trade['hunter']}: {trade['action']}"
        ), row=1, col=1)

    # Volume
    colors = ['red' if row['open'] - row['close'] >= 0 
          else 'green' for index, row in df.iterrows()]
    fig.add_trace(go.Bar(x=df['time'], y=df['volume'], marker_color=colors, name='Volume'), row=2, col=1)

    # Layout Styling
    fig.update_layout(
        title=f'Sovereign Flashback Story (Last {hours_back} Hours)',
        yaxis_title='Price',
        template='plotly_dark',
        height=800
    )

    # Save to HTML
    output_file = "sovereign_story.html"
    fig.write_html(output_file)
    print(f"\n✨ STORY SAVED TO: {os.path.abspath(output_file)}")
    print("   Open this file in your browser to see the interactive story.")

if __name__ == "__main__":
    try:
        asyncio.run(generate_visual_story())
    except KeyboardInterrupt:
        pass
