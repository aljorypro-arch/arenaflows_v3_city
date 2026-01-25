import os
import sys

# إضافة المسار الرئيسي للمشروع للسماح باستيراد المكونات
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.compiler.transpiler import ArenascriptTranspiler

def transpile_all():
    transpiler = ArenascriptTranspiler()
    src_dir = r"d:\SovereignCanvas\arenaflows_v2_city\src\strategies\codeArena"
    out_dir = r"d:\SovereignCanvas\arenaflows_v2_city\src\strategies"
    
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
        
    for filename in os.listdir(src_dir):
        if filename.endswith(".arena"):
            strategy_name = filename.replace(".arena", "")
            input_path = os.path.join(src_dir, filename)
            output_path = os.path.join(out_dir, f"strategy_{strategy_name.lower()}.py")
            
            print(f"🔄 Transpiling {filename} -> {os.path.basename(output_path)}...")
            
            with open(input_path, "r", encoding="utf-8") as f:
                code = f.read()
                
            python_code = transpiler.transpile(strategy_name, code)
            
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(python_code)
                
    print("✅ All strategies transpiled successfully.")

if __name__ == "__main__":
    transpile_all()
