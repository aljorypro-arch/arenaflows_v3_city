import sys
import os
sys.path.append("d:/SovereignCanvas/arenaflows_v2_city")
from src.compiler.transpiler import ArenascriptTranspiler

try:
    with open("d:/SovereignCanvas/arenaflows_v2_city/src/strategies/SovereignTitan.arena", "r", encoding="utf-8") as f:
        code = f.read()

    transpiler = ArenascriptTranspiler()
    python_code = transpiler.transpile("SovereignTitan", code)
    
    print("Transpilation successful!")
    print("Preview of generated Python code:")
    print(python_code[:500])
    
    # Check for vol_sma usage
    if 'await self.ta.vol_sma' in python_code:
        print("✅ Correctly invoking vol_sma")
    else:
        print("❌ FAILED to invoke vol_sma")

except Exception as e:
    print(f"Transpilation failed: {e}")
