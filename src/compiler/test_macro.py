"""Test Macro Processor"""
import sys
sys.path.insert(0, '../..')
from src.compiler.macro_processor import MacroProcessor

def test_macro_extraction():
    processor = MacroProcessor()
    code = """
macro check_rsi(period, limit):
    rsi := ta.rsi(close, {period})
    if rsi < {limit}:
        verdict({"action": "BUY"})

check_rsi(14, 30)
"""
    print("\n--- Testing Extraction ---")
    macros, clean_code = processor._extract_macros(code)
    
    if "check_rsi" in macros:
        print("✅ Macro extraction successful")
        print(f"Params: {macros['check_rsi'].params}")
        print(f"Body:\n{macros['check_rsi'].body}")
    else:
        print("❌ Macro extraction failed")
    
    if "macro check_rsi" not in clean_code:
        print("✅ Macro definition removed from code")
    else:
        print("❌ Macro definition still in code")

    return macros.get("check_rsi")

def test_macro_expansion():
    processor = MacroProcessor()
    code = """
macro check_rsi(period, limit):
    rsi := ta.rsi(close, {period})
    if rsi > {limit}:
        log("Overbought")

check_rsi(14, 70)
"""
    print("\n--- Testing Expansion ---")
    expanded = processor.process(code)
    print("Original Code with call:")
    print("check_rsi(14, 70)")
    print("\nExpanded Code:")
    print(expanded)
    
    if 'ta.rsi(close, 14)' in expanded and 'if rsi > 70' in expanded:
        print("✅ Macro expansion successful")
    else:
        print("❌ Macro expansion failed")

if __name__ == "__main__":
    test_macro_extraction()
    test_macro_expansion()
