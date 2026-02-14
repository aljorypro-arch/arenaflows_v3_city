"""
ArenaScript Strategy Compiler
Compiles an .arena strategy into a Python class file in src/strategies/active/
"""
import sys
import os
import logging

# Configure Logging (Knives Mode)
# logging.basicConfig(
#     level=logging.DEBUG,
#     format='%(name)s - %(levelname)s - %(message)s'
# )

# Ensure path
sys.path.insert(0, '../..')
from src.compiler.transpiler_v8 import ArenascriptTranspilerV8

def compile_strategy(strategy_name):
    print(f"🔨 Compiling {strategy_name}...")
    
    # 1. Locate File
    src_path = f"../../src/strategies/{strategy_name}.arena"
    if not os.path.exists(src_path):
        print(f"❌ Source not found: {src_path}")
        return

    with open(src_path, "r", encoding="utf-8") as f:
        code = f.read()

    # 2. Transpile
    try:
        transpiler = ArenascriptTranspilerV8()
        # Fix Import Resolver Path (Project Root/src)
        project_root = os.path.abspath(os.path.join(os.getcwd(), "../.."))
        src_root = os.path.join(project_root, "src")
        transpiler.import_resolver.base_path = src_root
        
        python_code = transpiler.transpile(strategy_name, code)
    except Exception as e:
        print(f"❌ Transpilation Error: {e}")
        return

    # 3. Create Output Directory
    out_dir = "../../src/strategies/active"
    os.makedirs(out_dir, exist_ok=True)
    
    # 4. Save Python File
    out_path = os.path.join(out_dir, f"{strategy_name}.py")
    
    # Add necessary imports ensuring they work in the Flashback environment
    # The transpiler adds imports, but we might need to adjust relative paths if needed.
    # Usually transpiler output: "from src.core.agent import BaseAgent"
    # This works if PYTHONPATH is set correctly (root of project).
    
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(python_code)
        
    print(f"✅ Compiled to: {out_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        compile_strategy(sys.argv[1])
    else:
        compile_strategy("Judge_Occurrence")
