import sys
import os
sys.path.append("d:/SovereignCanvas/arenaflows_v2_city")
from src.compiler.transpiler import ArenascriptTranspiler

try:
    with open("d:/SovereignCanvas/arenaflows_v2_city/src/strategies/RiseAndShine.arena", "r", encoding="utf-8") as f:
        code = f.read()

    transpiler = ArenascriptTranspiler()
    python_code = transpiler.transpile("RiseAndShine", code)
    
    print("Transpilation successful!")
    print("Preview of generated Python code:")
    print(python_code[:500])
except Exception as e:
    print(f"Transpilation failed: {e}")
