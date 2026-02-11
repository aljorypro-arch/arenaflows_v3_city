"""Test Import Resolver"""
import sys
import os
sys.path.insert(0, '../..')
from src.compiler.import_resolver import ImportResolver

def test_imports():
    # Setup dummy files
    if not os.path.exists("test_lib"):
        os.makedirs("test_lib")
    
    with open("test_lib/params.arena", "w", encoding='utf-8') as f:
        f.write('threshold := 30\nperiod := 14\n')
    
    with open("test_lib/utils.arena", "w", encoding='utf-8') as f:
        f.write('import params\nfunction check(val):\n    return val < threshold\n')

    print("\n--- Testing Import Resolver ---")
    
    resolver = ImportResolver(base_path=os.getcwd() + "/test_lib")
    
    code = """
import utils

rsi := ta.rsi(close, 14)
is_low := utils.check(rsi)
"""

    try:
        resolved = resolver.resolve_imports(code, "main_strategy")
        print("✅ Import resolution passed")
        print("Resolved Code:")
        print(resolved)
        
        if "threshold := 30" in resolved and "function check(val)" in resolved:
            print("✅ Content merged correctly")
        else:
            print("❌ Content missing")

    except Exception as e:
        print(f"❌ Import resolution failed: {e}")
        import traceback
        traceback.print_exc()
        
    # Cleanup
    import shutil
    try:
        shutil.rmtree("test_lib")
    except:
        pass

if __name__ == "__main__":
    test_imports()
