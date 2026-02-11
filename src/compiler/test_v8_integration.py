"""Test V8 Integration (Macros)"""
import sys
sys.path.insert(0, '../..')
from transpiler_v8 import ArenascriptTranspilerV8

def test_v8_macro_strategy():
    transpiler = ArenascriptTranspilerV8(use_legacy=False)
    
    code = """
Strategy "MacroTest"
Timeframe: 5m

macro check(indicator, val, action):
    if {indicator} > {val}:
        verdict({"action": "{action}", "confidence": 0.9})

rsi := ta.rsi(close, 14)
check(rsi, 70, SELL)

match := ta.crossover(close, 20)
if match:
    verdict({"action": "BUY"})
"""
    
    print("\n--- Testing V8 Transpilation (with Macros) ---")
    try:
        result = transpiler.transpile("MacroTest", code)
        
        # Check expansion
        if 'if self.vars["rsi"] > 70:' in result:
             print("✅ Macro expansion in V8 passed")
        else:
             print("❌ Macro expansion in V8 failed")
             print("Resulting code segment:")
             print(result)
             return

        if 'class Strategy_MacroTest' in result:
            print("✅ Class generation passed")
        
        if 'Generated with V8 Transpiler' in result:
             print("✅ V8 Header verified")
             
        # Print snippet
        print("\nGenerated Snippet:")
        lines = result.split('\n')
        for i, line in enumerate(lines):
            if 'get_verdict' in line:
                print('\n'.join(lines[i:i+15]))
                break
                
    except Exception as e:
        print(f"❌ Transpilation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_v8_macro_strategy()
