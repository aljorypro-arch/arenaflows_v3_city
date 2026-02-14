"""
Verify Full Debugger Integration
Transpiles a strategy and runs it with the Debugger attached.
"""
import sys
import os
import asyncio
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(name)s - %(message)s')
logger = logging.getLogger("DebuggerIntegrationTest")

sys.path.insert(0, '../../..')
from src.compiler.transpiler_v8 import ArenascriptTranspilerV8
from src.tools.debugger.debugger_core import get_debugger

# Mock BaseAgent for testing
class BaseAgent:
    
    # Mock 'ta' object class
    class TAMock:
        async def rsi(self, df, src, len): return 50
        async def crossover(self, df, src, len): return False
        
    def __init__(self):
        self.logger = logging.getLogger("MockAgent")
        self.vars = {}
        self.ta = self.TAMock()
        
    async def get_ohlcv(self, *args): return 100

async def run_integration_test():
    print("\n🐞 TESTING DEBUGGER INTEGRATION 🐞")
    print("----------------------------------")
    
    # 1. Define Strategy
    code = """
x := 10
y := 20
z := x + y
verdict({"final": z})
"""
    
    # 2. Transpile
    transpiler = ArenascriptTranspilerV8()
    python_code = transpiler.transpile("DebugTarget", code)
    print("✅ Transpiled Code generated")
    
    # 3. Dynamic Import / Execution
    # We need to execute the generated class definition
    
    # Patch imports in the generated code for our test environment
    # The generated code imports BaseAgent from src.core.agent
    # We want it to use OUR BaseAgent defined in this file.
    # The simplest way is to inject it into sys.modules or just remove the import line
    
    python_code = python_code.replace("from src.core.agent import BaseAgent", "")
    python_code = python_code.replace("from src.tools.debugger.debugger_core", "import sys; sys.path.insert(0, '../../..'); from src.tools.debugger.debugger_core")
    
    # Execute class definition
    exec_globals = {"BaseAgent": BaseAgent, "asyncio": asyncio}
    exec(python_code, exec_globals)
    
    StrategyClass = exec_globals["Strategy_DebugTarget"]
    print("✅ Strategy Class Created")
    
    # 4. Run Strategy with Debugger
    strategy = StrategyClass()
    await strategy.setup()
    
    debugger = get_debugger()
    debugger.reset()
    
    # Enable Breakpoint at Line 2 (x := 10)
    # The transpiler injects hooks. Let's see if we can catch it.
    print("Setting breakpoint at line 2...")
    debugger.set_breakpoint(2) 
    
    # Run in parallel
    task = asyncio.create_task(strategy.get_verdict())
    
    # Monitor
    await asyncio.sleep(0.5)
    
    if debugger.paused:
        print(f"✅ Debugger Paused at Line {debugger.current_line}")
        print(f"   Context: {debugger.get_context()}")
        
        ctx = debugger.get_context()
        if "x" in ctx and ctx["x"] == 10:
             print("✅ Variable 'x' is correct (10)")
        elif "x" not in ctx:
             print("⚠️ Variable 'x' not yet defined (expected at start of line 2)")
             
        print("Action: Step Over (to line 3)")
        debugger.step_over()
        
        await asyncio.sleep(0.5)
        if debugger.paused:
             print(f"✅ Stepped to Line {debugger.current_line}")
             ctx = debugger.get_context()
             if "x" in ctx: print(f"   Now x = {ctx['x']}")
             if "y" in ctx: print(f"   Now y = {ctx['y']}")
             
        print("Action: Resume")
        debugger.run()
    else:
        print(f"❌ Did not pause. Strategy State: {strategy.vars}")
    
    await task
    print("✅ Integration Test Finished")

if __name__ == "__main__":
    asyncio.run(run_integration_test())
