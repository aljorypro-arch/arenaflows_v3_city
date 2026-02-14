
import os
import sys

# Add project root to path
project_root = os.path.abspath(os.path.join(os.getcwd(), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.compiler.transpiler_v8 import ArenascriptTranspilerV8

def debug():
    transpiler = ArenascriptTranspilerV8()
    transpiler.import_resolver.base_path = os.path.join(project_root, "src")
    
    with open("../../src/strategies/Judge_Occurrence.arena", "r", encoding="utf-8") as f:
        code = f.read()
    
    print("--- Debugging Transpilation ---")
    
    # Manually run pipeline steps to inspect intermediate
    try:
        # 1. Imports
        code_with_imports = transpiler.import_resolver.resolve_imports(code, "Judge_Occurrence")
        # print("--- After Imports ---")
        # print(code_with_imports[:500])
        
        # 2. Macros
        code_expanded = transpiler.macro_processor.process(code_with_imports)
        
        # 3. Loops
        code_loops = transpiler.loop_parser.parse_loops(code_expanded)
        
        # 4. Match
        code_match = transpiler.match_parser.parse_matches(code_loops)
        
        # 5. Functions
        functions, code_clean = transpiler.function_parser.parse_functions(code_match)
        
        lines = code_clean.split('\n')
        for i, line in enumerate(lines):
            indent = len(line) - len(line.lstrip())
            if i >= 60 and i <= 100:
                print(f"{i+1:03d} | {line} [Indent: {indent}]")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug()
