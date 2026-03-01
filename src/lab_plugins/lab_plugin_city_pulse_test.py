import os
import sys
from typing import Dict

import asyncio
import logging
import subprocess
from src.core.bus import MessageBus
from src.agents.market_hunter import MarketHunter
from src.agents.conan import ConanAgent
from src.court.kernel import CourtKernel
from src.simulator.exchange import SovereignExchange
import json

# Calculate project root path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

# Add project root to sys.path
sys.path.insert(0, project_root)

async def run_forensic(context: Dict) -> Dict:
    # Default mode if no specific mode is provided
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        stream=sys.stdout
    )
    
    # 1. Initialize the MessageBus
    bus = MessageBus()
    
    # 2. Instantiate agents and services
    hunter = MarketHunter("Hunter-01", bus)
    conan = ConanAgent("Conan-2.0", bus)
    court = CourtKernel("HighCourt", bus)
    exchange = SovereignExchange("SovereignSim", bus)
    
    # 3. Start agents and services
    await hunter.run()
    await conan.run()
    await court.run()
    await exchange.run()
    
    # 4. Start the MessageBus task
    bus_task = asyncio.create_task(bus.start())
    
    print("\n" + "="*50)
    print("🏰 ArenaFlows V8 City Pulsing Now 🏰")
    print("="*50 + "\n")
    
    # Simulate a 5-second life cycle
    await asyncio.sleep(5)
    
    if mode == 'FULL_RECONSTRUCTION':
        print("\n--- 🚨 Simulating Sovereign Decree to Freeze Operations ---")
        await bus.publish("sovereign.decree", {"type": "FREEZE"}, sender="SovereignUser")
        
        # Wait for 2 seconds before stopping
        await asyncio.sleep(2)
    
    # 5. Stop the hunter and exchange, stop the MessageBus task
    if mode == 'FULL_RECONSTRUCTION':
        await hunter.stop_hunting()
        await bus.stop()
        bus_task.cancel()
        print("\n--- City Stability Saved, Safe Withdrawal ---")
    
    return {"status": "success", "message": "City Pulsing Simulation Complete"}

if __name__ == "__main__":
    context = {}
    result = asyncio.run(run_forensic(context))
    print(json.dumps(result, indent=4))