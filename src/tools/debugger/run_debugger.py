"""
ArenaScript V8 Interactive Debugger Runner
Script to launch a strategy in Debug Mode.

Usage:
    python run_debugger.py <StrategyName>

Example:
    python run_debugger.py Legacy_Reborn
"""
import sys
import os
import asyncio
import logging
import argparse

# Setup Logic
sys.path.insert(0, '../..')
from src.compiler.transpiler_v8 import ArenascriptTranspilerV8
from src.tools.debugger.debugger_core import get_debugger
from src.tools.debugger.debug_cli import DebugCLI

# Mock Agent Environment (Minimal for running strategy)
from src.core.agent import BaseAgent
class MockLiveAgent(BaseAgent):
    def __init__(self):
        self.logger = logging.getLogger("LiveAgent")
        self.vars = {}
        # Mock minimal components
        class TAMock:
            async def rsi(self, *args): return 55.0
            async def ema(self, *args): return 100.0
            async def atr(self, *args): return 1.5
            async def crossover(self, *args): return False
            async def crossunder(self, *args): return False
        self.ta = TAMock()
        
    async def get_ohlcv(self, *args): return 150.0 # Mock price
    async def get_df(self): return None

async def main():
    parser = argparse.ArgumentParser(description="ArenaScript Debugger")
    parser.add_argument("strategy", help="Name of the strategy file (without .arena)")
    args = parser.parse_args()
    
    strategy_name = args.strategy
    arena_file = os.path.join(os.getcwd(), "../../strategies", f"{strategy_name}.arena")
    
    # Try local compiler folder if not found (for tests)
    if not os.path.exists(arena_file):
        arena_file = os.path.join(os.getcwd(), "../../compiler", f"{strategy_name}.arena")
        
    if not os.path.exists(arena_file):
        print(f"❌ Strategy file not found: {arena_file}")
        return

    print(f"🔨 Loading {strategy_name}...")
    with open(arena_file, "r", encoding="utf-8") as f:
        code = f.read()

    # Transpile
    transpiler = ArenascriptTranspilerV8()
    python_code = transpiler.transpile(strategy_name, code)
    
    if not python_code:
        print("❌ Transpilation failed.")
        return

    print("✅ Transpiliation complete.")
    
    # Prepare Runtime
    exec_globals = {
        "BaseAgent": MockLiveAgent, # Use our Mock instead of real core
        "asyncio": asyncio,
        "get_debugger": get_debugger
    }
    
    try:
        # Patch imports to use our Mock
        python_code = python_code.replace("from src.core.agent import BaseAgent", "")
        python_code = python_code.replace("from src.tools.debugger.debugger_core import get_debugger", "") # generic import 
        
        exec(python_code, exec_globals)
        StrategyClass = exec_globals[f"Strategy_{strategy_name}"]
    except Exception as e:
        print(f"❌ Execution Error: {e}")
        return

    # Initialize
    strategy = StrategyClass()
    await strategy.setup()
    
    debugger = get_debugger()
    debugger.reset()
    
    # Start CLI in background
    cli = DebugCLI(debugger)
    cli_task = asyncio.create_task(cli.start_interactive_session())
    
    print("\n🚀 Starting Strategy Execution...")
    try:
        # Run verdict logic
        # In a real loop this would run every candle. Here we run once.
        await strategy.get_verdict()
        print("\n🏁 Strategy Finished.")
    except Exception as e:
        print(f"\n💥 Runtime Exception: {e}")
        
    debugger.running = False # Stop CLI
    await cli_task

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
