"""
🚀⚡ الوميض المرتد السريع - اختبار كورونا (Corona Turbo Audit V2)
الهدف: الحصول على نتائج فورية للسيادة حول أداء القضاة في مارس 2020.
تحسين: تحويل بيانات 5m إلى 15m لتناسب محرك Fusion.
"""

import os
import sys
import asyncio
import logging
from datetime import datetime
import pandas as pd
import json

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_Vector import SovereignReplay_Vector as SovereignReplay
from src.court2.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court2.judges.trend import Judge_Trend
from src.court2.judges.market_maker import Judge_MarketMaker
from src.court2.data_warehouse import warehouse
from src.court.judge_loader import JudgeLoader

async def fast_corona_audit():
    bus = MessageBus()
    karma = KarmaLedger(storage_path="data/karma_ledger_corona_fast.json")
    
    # Selection
    strategies_path = os.path.join(os.path.dirname(__file__), "..", "src", "strategies", "active")
    plugin_judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    primary_judge = next((j for j in plugin_judges if j.name == "Judge_Sovereign_SwingMACD"), None)
    
    if not primary_judge:
        print("❌ Judge_Sovereign_SwingMACD NOT FOUND!")
        return

    judges = [
        primary_judge, 
        Judge_Trend(weight=3.0), 
        Judge_MarketMaker(weight=2.0)
    ]
    
    # تعيين وزن القاضي الأساسي ليكون الأعلى (The Supreme Judge)
    primary_judge.weight = 10.0

    
    # Execution Layer
    simulator = SovereignExchange("Simulator", bus, initial_balance=3000.0, silent_mode=True)
    await simulator.reset(initial_usdt=3000.0)
    gate = SovereignGate(bus, None, simulator, mode="DEMO", leverage=5.0)

    # Storage
    from src.court.judicial_db import JudicialRecorderDB
    recorder = JudicialRecorderDB(db_path="data/court_flashback/audit_corona_turbo.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    symbol = "BTCUSDT"
    timeframe = "15m" 
    
    # Load 5m data and resample
    corona_data_path_5m = "data/parquet_db/BTCUSDT_5m_corona.parquet"
    if not os.path.exists(corona_data_path_5m):
        print(f"❌ File not found: {corona_data_path_5m}")
        return
        
    df_5m = pd.read_parquet(corona_data_path_5m)
    
    # Resample to 15m
    print("🔄 Resampling 5m data to 15m for Fusion Protocol...")
    df_15m = df_5m.resample('15min').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum'
    }).dropna()
    
    # Start and End for the crash
    crash_start = '2020-03-12 00:00:00'
    crash_end = '2020-03-13 23:59:00'
    
    # 🎯 STAGE 1: Pre-warming (100 candles before crash)
    warmup_mask = (df_15m.index < crash_start)
    warmup_data = df_15m[warmup_mask].tail(100)
    
    # 🎯 STAGE 2: Focus Data (The Crash)
    focus_mask = (df_15m.index >= crash_start) & (df_15m.index <= crash_end)
    focus_data = df_15m[focus_mask].copy()
    
    print(f"\n⚡ TURBO AUDIT START: March 2020 Crash Period (15m)")
    print(f"🧬 Warming up judges with {len(warmup_data)} candles...")
    
    trades = []
    async def on_trade(event):
        p = event.payload
        if p.get("status") in ["FILLED", "PARTIALLY_FILLED"]:
            trades.append(p)
            print(f"💰 [TRADE] {p.get('side')} {symbol} at {p.get('price')} | Time: {p.get('timestamp')}")

    bus.subscribe("trade.order_status", on_trade)

    async def trigger(payload):
        warehouse.update_candle(payload)
        price = float(payload['close'])
        simulator.current_prices[symbol] = price
        from src.core.bus import ArenaEvent
        event = ArenaEvent(priority=1, topic="market.ohlcv", payload=payload, sender="Chronos")
        
        # 🧠 Activate Simulator SL/TP Logic
        await simulator.on_ohlcv_update(event)
        
        # Update Plugin Judge specifically
        if fusion_judge:
             await fusion_judge.on_market_data(event)
        for j in judges:
            if hasattr(j, 'on_market_ohlcv_sync'): await j.on_market_ohlcv_sync(event)
        await council.convene({symbol: price}, position=None)

    # Warmup loop
    for i in range(len(warmup_data)):
        payload = warmup_data.iloc[i].to_dict() | {'timestamp': warmup_data.index[i], 'symbol': symbol, 'timeframe': timeframe}
        warehouse.update_candle(payload)
        event = type("Event", (object,), {"payload": payload})
        if fusion_judge: await fusion_judge.on_market_data(event)

    print("🚀 Running Simulation...")
    tasks = [asyncio.create_task(bus.start()), asyncio.create_task(simulator.run())]
    for j in judges:
        if hasattr(j, 'run'): tasks.append(asyncio.create_task(j.run()))

    for i in range(len(focus_data)):
        await trigger(focus_data.iloc[i].to_dict() | {'timestamp': focus_data.index[i], 'symbol': symbol, 'timeframe': timeframe})
        if i % 10 == 0: print(f"⏳ Progress: {i}/{len(focus_data)} candles processed...")

    print("\n" + "="*50)
    print("📈 FINAL RESULTS FOR CORONA CRASH:")
    total_equity = simulator.get_total_equity()
    print(f"💸 Final USDT Balance: ${simulator.balances.get('USDT', 0):.2f}")
    print(f"👑 Total Equity Value: ${total_equity:.2f}")
    print(f"📊 Net PnL: ${total_equity - 3000:.2f} ({((total_equity-3000)/3000)*100:+.2f}%)")
    print(f"⚖️ Total Decisions Made: {len(focus_data)}")
    print(f"🤝 Trades Executed: {len(trades)}")
    
    if trades:
        print("\n📜 Trade List:")
        for t in trades:
            print(f"- {t.get('side')} {symbol} @ {t.get('price')} ({t.get('timestamp')})")
    else:
        print("\n🛡️ الاستنتاج: المجلس قرر البقاء خارج السوق تماماً (NO TRADES).")
    print("="*50)

    for t in tasks: t.cancel()
    await bus.stop()

if __name__ == "__main__":
    asyncio.run(fast_corona_audit())
