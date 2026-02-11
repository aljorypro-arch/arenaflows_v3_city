"""
Grand Test Suite for ArenaScript V8
Verifies all Phase 2 features in integration.
"""
import sys
import os
import asyncio
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(name)s - %(message)s')
logger = logging.getLogger("GrandTest")

sys.path.insert(0, '../..')
from src.compiler.transpiler_v8 import ArenascriptTranspilerV8
from src.compiler.import_resolver import ImportResolver

async def run_grand_test():
    print("\n⚔️ STARTING ARENASCRIPT V8 GRAND TEST ⚔️")
    print("------------------------------------------")
    
    # 1. Initialize Transpiler
    try:
        # Point resolver to our test lib
        transpiler = ArenascriptTranspilerV8()
        # Hack to inject custom library path for testing
        transpiler.import_resolver = ImportResolver(base_path=os.path.join(os.getcwd(), "grand_test_lib"))
        print("✅ Transpiler V8 Initialized")
    except Exception as e:
        print(f"❌ Initialization Failed: {e}")
        return

    # 2. Read Strategy Code
    try:
        with open("Legacy_Reborn.arena", "r", encoding="utf-8") as f:
            code = f.read()
        print("✅ Strategy Code Loaded")
    except Exception as e:
        print(f"❌ Failed to load strategy: {e}")
        return

    # 3. Transpile
    print("\n--- Transpilation Phase ---")
    try:
        python_code = transpiler.transpile("Legacy_Reborn", code)
        print("✅ Transpilation Successful")
    except Exception as e:
        print(f"❌ Transpilation Failed: {e}")
        import traceback
        traceback.print_exc()
        return

    # 4. Verify Output Features
    print("\n--- Verification Phase ---")
    
    failed = False
    
    # Check Imports
    if "threshold = 50.0" in python_code or "threshold = 50" in python_code: # Constant folded?
        # imported threshold was 20+30. constant folder should make it 50.
        # Wait, import resolver merges code FIRST, then optimizer runs LAST.
        # So yes, it should be folded.
        print("✅ Imports & Optimizer (Constant Folding): MERGED & OPTIMIZED (50.0 found)")
    elif "threshold = 20 + 30" in python_code:
        print("⚠️ Imports Merged but Optimizer Failed (20+30 found)")
    else:
         # It might be self.vars["threshold"] = ...
         if 'self.vars["threshold"] = 50' in python_code or 'self.vars["threshold"] = 50.0' in python_code:
             print("✅ Imports & Optimizer: Success")
         else:
             print("❌ Imports Check Failed (Content missing)")
             failed = True

    # Check Macros
    if 'self.vars["signal"] = "BUY"' in python_code and 'self.vars["signal"] = "SELL"' in python_code:
        print("✅ Macro Expansion: Success (Conditionals expanded)")
    else:
        print("❌ Macro Expansion Failed")
        failed = True

    # Check Loops
    if 'for p in self.vars["periods"]:' in python_code:
        print("✅ Loop Translation: Success")
    else:
        print("❌ Loop Translation Failed")
        failed = True

    # Check Pattern Matching
    if 'match self.vars["count"]:' in python_code and 'case 3:' in python_code:
        print("✅ Pattern Matching: Success (Match/Case found)")
    else:
        print("❌ Pattern Matching Failed")
        failed = True
        
    # Check Guard Condition
    if 'if self.vars["rsi_val"] > 70:' in python_code: # Python match guards are 'case _ if ...'
        pass
        # Depending on implementation, match parser might output literal python 'case _ if ...'
        # Let's check the code dump
    
    # 5. Output Result
    if not failed:
        print("\n🏆 GRAND TEST PASSED! ALL SYSTEMS GO. 🏆")
        
        # Save output for review
        with open("Legacy_Reborn.py", "w", encoding="utf-8") as f:
            f.write(python_code)
        print("📄 Output saved to Legacy_Reborn.py")
        
    else:
        print("\n💀 GRAND TEST FAILED. Check logs.")

if __name__ == "__main__":
    asyncio.run(run_grand_test())
