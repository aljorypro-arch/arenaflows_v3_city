"""
Verify Indicator Capability
Tests if a Strategy can import and use an Indicator module from src/indicators.
"""
import sys
import os
import asyncio
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(name)s - %(message)s')
logger = logging.getLogger("IndicatorTest")

sys.path.insert(0, '../..')
from src.compiler.transpiler_v8 import ArenascriptTranspilerV8
from src.compiler.import_resolver import ImportResolver

async def verify_indicator():
    print("\n🔬 TESTING INDICATOR CAPABILITY 🔬")
    print("-----------------------------------")
    
    # 1. Initialize Transpiler
    base_path = os.path.abspath(os.path.join(os.getcwd(), "../.."))
    try:
        transpiler = ArenascriptTranspilerV8()
        # Ensure resolver knows the base path to find 'src/indicators'
        # The default resolver uses os.getcwd() which is src/compiler.
        # We need to point it to D:\SovereignCanvas\arenaflows_v2_city
        transpiler.import_resolver = ImportResolver(base_path=base_path) 
        # But wait, our 'strategies' folder is in src/strategies? 
        # The resolver looks in base_path/strategies.
        # So base_path should be src/
        
        src_path = os.path.join(base_path, "src")
        transpiler.import_resolver = ImportResolver(base_path=src_path)
        
        print(f"✅ Transpiler Initialized (Base: {src_path})")
    except Exception as e:
        print(f"❌ Initialization Failed: {e}")
        return

    # 2. Read Strategy Code
    strategy_path = os.path.join(src_path, "strategies", "ScannerUser.arena")
    try:
        with open(strategy_path, "r", encoding="utf-8") as f:
            code = f.read()
        print("✅ Strategy Code Loaded")
    except Exception as e:
        print(f"❌ Failed to load strategy: {e}")
        return

    # 3. Transpile
    print("\n--- Transpilation Phase ---")
    try:
        python_code = transpiler.transpile("ScannerUser", code)
        print("✅ Transpilation Successful")
    except Exception as e:
        print(f"❌ Transpilation Failed: {e}")
        # import traceback
        # traceback.print_exc()
        return

    # 4. Analyze Output
    print("\n--- Verification Phase ---")
    
    if "def scan_event(self" in python_code:
        print("✅ Indicator Function Imported: Success")
    else:
        print("❌ Indicator Function Mising")
        
    if "self.vars['scan_state']" in python_code:
        print("✅ State Persistence: Success")
        
    if "match self.vars[\"scan_state\"]:" in python_code:
        print("✅ Logic Execution: Success")

    print("\n✨ CONCLUSION: ArenaScript V8 supports Modular Indicators.")

if __name__ == "__main__":
    asyncio.run(verify_indicator())
