import os
import sys
import asyncio
import logging

# Setup Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.bus import MessageBus
from src.agents.replay_agent_v2 import SovereignReplay
from src.agents.strategy_sovereigntitan_optimized import Strategy_SovereignTitan_OPTIMIZED
from src.agents.strategy_riseandshine import Strategy_RiseAndShine

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("MissionControl")

async def mission_start():
    # 1. Initialize the Isolated Battleground
    bus = MessageBus()
    bus_task = asyncio.create_task(bus.start())
    
    # 2. Deploy The Time Lord (Replay Agent)
    # We use '15m' because Titan is optimized for 15m/1h, but Replay usually drives the base timeframe.
    # Let's use 15m to match Titan's primary timeframe.
    replay = SovereignReplay("Chronos", bus, symbol="BTCUSDT", timeframe="15m")
    
    # 3. Deploy The Target (Sovereign Titan)
    rise_and_shine = Strategy_RiseAndShine("RiseAndShine", bus)
    rise_and_shine.simulation_mode = True # Critical: Tell agent not to execute real orders
    
    # 4. Wiring
    await replay.setup()
    await rise_and_shine.run()
    
    # 5. Connect Logger to Intent Bus
    candle_count = 0
    async def on_intent(event):
        nonlocal candle_count
        candle_count += 1
        
        payload = event.payload
        action = payload.get("action")
        
        # Print actual trades
        if action != "WAIT":
            print(f"\n🎯 [AGENT DECISION] {payload['timestamp']} | {action} | Confidence: {payload.get('confidence',0)}")
            print(f"   Reason: {payload.get('basis')}")
            
        # Print Heartbeat every 50 candles
        elif candle_count % 50 == 0:
             print(f"💓 [PULSE] Candle {candle_count}: {action} | {payload.get('basis')}")

    bus.subscribe("court.intent", on_intent)

    # 6. Execute Time Warp
    print("\n🚀 MISSION START: Targeting SovereignTitan_OPTIMIZED with Historical Data...")
    print("⏳ Warming up Agent Memory (first ~200 candles may be silent)...")
    print("----------------------------------------------------------------")
    
    # Run for 2000 candles to ensure deep EMA calculates correctly
    await replay.start_warp(speed=200, max_candles=2000)
    
    print("\n✅ MISSION COMPLETE.")

if __name__ == "__main__":
    try:
        asyncio.run(mission_start())
    except KeyboardInterrupt:
        print("\n🛑 Mission Aborted.")
