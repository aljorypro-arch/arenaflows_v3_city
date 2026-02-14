"""Test Debugger Core"""
import sys
import asyncio
sys.path.insert(0, '../../..')
from src.tools.debugger.debugger_core import ArenaDebugger

async def mock_strategy(debugger):
    """Simulate a running strategy"""
    print("Strategy Started")
    vars = {"x": 0}
    
    for i in range(1, 6): # Lines 1 to 5
        vars["x"] = i
        print(f"Executing Line {i}...")
        await debugger.checkpoint(i, vars)
        print(f"Finished Line {i}")
        
    print("Strategy Finished")

async def debugger_controller(debugger):
    """Simulate user interaction"""
    await asyncio.sleep(0.1) # Let strategy start
    
    print("\n--- User: Setting Breakpoint at Line 3 ---")
    debugger.set_breakpoint(3)
    
    # Wait for pause
    while not debugger.paused:
        await asyncio.sleep(0.1)
        
    print(f"\n--- User: Debugger Paused at Line {debugger.current_line} ---")
    print(f"Vars: {debugger.get_context()}")
    
    print("\n--- User: Step Over ---")
    debugger.step_over() # Should execute line 3 and pause at line 4
    
    await asyncio.sleep(0.1)
    # Wait for next pause
    while not debugger.paused:
        await asyncio.sleep(0.1)
        
    print(f"\n--- User: Debugger Paused at Line {debugger.current_line} ---")
    
    print("\n--- User: Run (Resume) ---")
    debugger.run() # Should finish the rest

async def run_test():
    debugger = ArenaDebugger()
    
    # Run both simultaneously
    await asyncio.gather(
        mock_strategy(debugger),
        debugger_controller(debugger)
    )

if __name__ == "__main__":
    try:
        asyncio.run(run_test())
        print("\n✅ Debugger Test Passed")
    except Exception as e:
        print(f"\n❌ Debugger Test Failed: {e}")
