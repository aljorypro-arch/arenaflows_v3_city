import os
import sys
import asyncio
import logging
from datetime import datetime, timedelta
import pandas as pd
import subprocess

# Setup Path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.strategies.Judge_Sovereign_Lite import Judge_Sovereign_Lite

# Logging Setup
logging.basicConfig(level=logging.WARNING, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("LiteVerify")

async def run_forensic(context: dict) -> dict:
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    print("\n" + "="*80)
    print(f"👑🏹 SOVEREIGN LITE JUDGE VERIFICATION - {mode}")
    print("="*80 + "\n")
    
    bus = MessageBus()
    karma = KarmaLedger()
    
    # Initialize Lite Judge
    lite_judge = Judge_Sovereign_Lite("Judge_Sovereign_Lite", bus)
    judges = [lite_judge]
    
    print(f"📊 Active Judges: {lite_judge.name}")
    
    # Setup Simulator & Gate
    simulator = SovereignExchange("Simulator", bus, initial_balance=100000.0)
    await simulator.reset(initial_usdt=100000.0)
    gate = SovereignGate(bus, executor_live=None, executor_sim=simulator, mode="DEMO", leverage=5.0)
    recorder = JudicialRecorderDB()
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # Setup Replay Engine
    replay = SovereignReplay("Chronos_Sovereign", bus, symbol="BTCUSDT", timeframe="15m")
    
    trade_events = []
    
    async def on_trade_event(event):
        p = event.payload
        if p.get("status") == "FILLED":
            trade_events.append(p)
            print(f"✅ TRADE: {p.get('side')} @ ${p.get('price', 0):.2f} | Confidence: {p.get('confidence', 0)}%")
    
    candle_count = 0
    async def sovereign_trigger(event):
        nonlocal candle_count
        candle_count += 1
        if candle_count % 100 == 0:
            print(f"⌛ Processed {candle_count} candles...")
        
        p = event.payload
        current_price = float(p['close'])
        simulator.current_prices["BTCUSDT"] = current_price
        await council.convene({"BTCUSDT": current_price}, position=None)
    
    bus.subscribe("execution.filled", on_trade_event)
    bus.subscribe("market.ohlcv", sovereign_trigger)
    
    print("🛠️ Setting up Replay...")
    await replay.setup()
    print("✅ Replay Setup Complete.")
    
    if replay.data is None or replay.data.empty:
        print("❌ No data available!")
        return
    
    # Run for last 1 day for speed
    last_data_time = replay.data.index.max()
    start_date = last_data_time - timedelta(days=1)
    end_date = last_data_time
    
    candles_count = len(replay.data[(replay.data.index >= start_date) & (replay.data.index <= end_date)])
    
    print(f"🚀 Simulation Starting: Last 1 Day ({candles_count} candles)")
    print("🏎️ Engaging Warp Drive...")
    
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(simulator.run()),
        asyncio.create_task(replay.run()),
        asyncio.create_task(lite_judge.run())
    ]
    
    # Warp speed simulation
    await replay.start_warp(start_date=start_date, speed=500, max_candles=candles_count)
    
    print("\n" + "="*80)
    print("📊 VERIFICATION RESULTS")
    print("="*80)
    
    final_balance = simulator.balances.get('USDT', 100000.0)
    pnl = final_balance - 100000.0
    pnl_pct = (pnl / 100000.0) * 100
    
    print(f"📈 Trades:      {len(trade_events)}")
    print(f"💰 Final USDT:  ${final_balance:.2f}")
    print(f"📊 PnL:         ${pnl:+.2f} ({pnl_pct:+.2f}%)")
    
    # Cleanup
    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(run_forensic(context={}))