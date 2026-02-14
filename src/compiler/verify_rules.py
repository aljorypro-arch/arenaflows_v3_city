"""
Verify Constitutional Guard
Tests if the transpiler correctly rejects violating code.
"""
import sys
import logging
import asyncio

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(name)s - %(message)s')
logger = logging.getLogger("RuleTest")

sys.path.insert(0, '../..')
from src.compiler.transpiler_v8 import ArenascriptTranspilerV8

async def run_rule_test():
    print("\n👮 TESTING CONSTITUTIONAL GUARD 👮")
    print("---------------------------------")
    
    transpiler = ArenascriptTranspilerV8()
    
    # Bundle of Violating Strategies
    test_cases = [
        ("Violation_Print", """
print("Hello World") 
verdict("BUY")
"""),
        ("Violation_Exec", """
exec("os.system('rm -rf /')")
verdict("BUY")
"""),
        ("Violation_NoVerdict", """
x := 10
y := 20
"""),
        ("Valid_Strategy", """
log("Safe Logging")
verdict("BUY")
""")
    ]
    
    passed_tests = 0
    
    for name, code in test_cases:
        print(f"\nTesting: {name}")
        try:
            transpiler.transpile(name, code)
            
            if "Violation" in name:
                print(f"❌ FAILED: Checking {name} - Should have raised error but succeeded.")
            else:
                print(f"✅ PASSED: {name} compiled successfully.")
                passed_tests += 1
                
        except ValueError as e:
            if "Violation" in name:
                print(f"✅ PASSED: Caught violation: {e}")
                passed_tests += 1
            else:
                print(f"❌ FAILED: Checking {name} - False positive error: {e}")
                
    if passed_tests == 4:
        print("\n🏆 ALL RULE TESTS PASSED")
    else:
        print("\n💀 SOME TESTS FAILED")

if __name__ == "__main__":
    asyncio.run(run_rule_test())
