"""
Verify Debugger Core Logic (Non-Interactive)
"""
import sys
import asyncio
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(name)s - %(message)s')
logger = logging.getLogger("DebuggerTestV2")

sys.path.insert(0, '../../..')
from src.tools.debugger.debugger_core import ArenaDebugger

async def run_verification():
    print("\n🔬 VERIFYING DEBUGGER CORE 🔬")
    print("----------------------------")
    
    debugger = ArenaDebugger()
    
    # Test 1: Breakpoints
    print("\n[Test 1] Breakpoint Hit")
    debugger.set_breakpoint(3)
    
    # We will run a loop and expect a pause at line 3
    paused_at_3 = False
    
    async def mock_execution():
        nonlocal paused_at_3
        print("Exec: Line 1")
        await debugger.checkpoint(1, {"val": 1})
        print("Exec: Line 2")
        await debugger.checkpoint(2, {"val": 2})
        print("Exec: Line 3 (Expect Pause)")
        
        # This await should BLOCK until we release it
        # We can't easily verify blocking in single thread unless we use tasks
        await debugger.checkpoint(3, {"val": 3})
        
        print("Exec: Line 4")
        await debugger.checkpoint(4, {"val": 4})
    
    # Start execution task
    exec_task = asyncio.create_task(mock_execution())
    
    # Wait a bit
    await asyncio.sleep(0.5)
    
    if debugger.paused and debugger.current_line == 3:
        print("✅ Debugger Paused correctly at Line 3")
        print(f"   Context: {debugger.get_context()}")
        paused_at_3 = True
    else:
        print("❌ Debugger Failed to Pause")
        
    # Resume
    print("Action: Run (Resume)")
    debugger.run()
    
    await exec_task
    print("✅ Execution Finished")
    
    # Test 2: Stepping
    print("\n[Test 2] Stepping")
    debugger.reset()
    debugger.set_breakpoint(1) # Pause at start
    
    async def mock_step_execution():
        await debugger.checkpoint(1, {"step": 1})
        await debugger.checkpoint(2, {"step": 2})
        await debugger.checkpoint(3, {"step": 3})
        
    step_task = asyncio.create_task(mock_step_execution())
    await asyncio.sleep(0.5)
    
    if debugger.paused and debugger.current_line == 1:
        print("✅ Paused at 1")
    else:
         print(f"❌ Failed to pause at 1. State: {debugger.paused}, Line: {debugger.current_line}")

    print("Action: Step Over")
    debugger.step_over()
    await asyncio.sleep(0.5)
    
    if debugger.paused and debugger.current_line == 2:
        print("✅ Stepped to 2 (Paused correcly)")
    else:
        print(f"❌ Failed Step. State: {debugger.paused}, Line: {debugger.current_line}")
        
    # Resume to finish
    debugger.run()
    await step_task

if __name__ == "__main__":
    asyncio.run(run_verification())
