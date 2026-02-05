
import sys
import os
import logging
import asyncio

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.court.judge_loader import JudgeLoader
from src.core.bus import MessageBus

async def debug_loading():
    logging.basicConfig(level=logging.INFO)
    bus = MessageBus()
    
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "src/strategies"))
    print(f"Scanning: {strategies_dir}")
    
    judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    
    print("\n--- LOADED JUDGES ---")
    for j in judges:
        print(f"✅ {j.name}")
        
    target_names = [
        "Strategy_SovereignDerivatives",
        "Strategy_SovereignRubberBand",
        "Strategy_SovereignMagnet",
        "Strategy_SovereignTrust"
    ]
    
    print("\n--- VALIDATION ---")
    loaded_names = [j.name for j in judges]
    for target in target_names:
        status = "OK" if target in loaded_names else "MISSING ❌"
        print(f"{target}: {status}")

if __name__ == "__main__":
    asyncio.run(debug_loading())
