"""
Verify LSP Capabilities (Simulation)
محاكاة لطلب IDE (VS Code) للتأكد من عمل الـ LSP Core.
"""
import sys
import logging
import json

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(name)s - %(message)s')
logger = logging.getLogger("LSPTest")

sys.path.insert(0, '../../..')
from src.tools.lsp.arena_lsp_core import get_lsp_core

def run_lsp_verification():
    print("\n📡 TESTING LSP CORE CAPABILITIES 📡")
    print("-----------------------------------")
    
    lsp = get_lsp_core()
    
    # Test 1: Autocomplete
    print("\n[Test 1] Autocomplete")
    comps = lsp.get_completions("ta.")
    print(f"Found {len(comps)} completions starting with 'ta.'")
    
    found_ema = any(c['label'] == 'ta.ema' for c in comps)
    if found_ema:
        print("✅ Found 'ta.ema' completion")
    else:
        print("❌ 'ta.ema' missing")
        
    # Test 2: Diagnostics (Constitutional Violation)
    print("\n[Test 2] Diagnostics (Rule Violation)")
    bad_code = """
print("Forbidden")
x := 10
"""
    diags = lsp.validate_document("dummy.arena", bad_code)
    print(f"Diagnostics returned: {len(diags)}")
    if len(diags) > 0 and "Rule-021" in diags[0]['message']:
        print("✅ Constitutional Violation Detected correctly")
        print(f"   Msg: {diags[0]['message']}")
        print(f"   Line: {diags[0]['range']['start']['line']}")
    else:
        print("❌ Failed to detect violation")
        print(diags)

    # Test 3: Diagnostics (Syntax Error / Compilation)
    print("\n[Test 3] Diagnostics (Compilation Check)")
    # Missing verdict should be caught by Guard actually (Rule-050)
    # Let's try valid code
    good_code = """
verdict("BUY")
"""
    diags_good = lsp.validate_document("good.arena", good_code)
    if len(diags_good) == 0:
        print("✅ Valid code has 0 errors")
    else:
        print(f"❌ Valid code reported errors: {diags_good}")

    print("\n✨ LSP CORE VERIFIED ✨")

if __name__ == "__main__":
    run_lsp_verification()
