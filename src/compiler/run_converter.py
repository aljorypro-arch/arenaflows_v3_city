import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.compiler.transpiler import ArenascriptTranspiler

def convert_all_arena_strategies():
    input_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src/strategies/codeArena"))
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src/strategies"))
    
    transpiler = ArenascriptTranspiler()
    
    if not os.path.exists(input_dir):
        print(f"❌ Input directory not found: {input_dir}")
        return

    print(f"🔍 Scanning for .arena files in: {input_dir}")
    count = 0
    
    for f in os.listdir(input_dir):
        if f.endswith(".arena"):
            strategy_name = f[:-6] # Remove .arena extension
            input_path = os.path.join(input_dir, f)
            output_path = os.path.join(output_dir, f"{strategy_name}.py")
            
            print(f"⚙️  Transpiling {f} -> {strategy_name}.py ...")
            
            try:
                with open(input_path, "r", encoding="utf-8") as infile:
                    code = infile.read()
                    
                python_code = transpiler.transpile(strategy_name, code)
                
                with open(output_path, "w", encoding="utf-8") as outfile:
                    outfile.write(python_code)
                    
                print(f"✅ Created: {output_path}")
                count += 1
            except Exception as e:
                print(f"❌ Error transpiling {f}: {e}")
                
    print(f"\n✨ Conversion complete. {count} files processed.")

if __name__ == "__main__":
    convert_all_arena_strategies()
