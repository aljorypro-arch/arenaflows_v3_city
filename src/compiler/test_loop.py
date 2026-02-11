"""Test Loop Parser"""
import sys
sys.path.insert(0, '../..')
from src.compiler.loop_parser import LoopParser

def test_loops():
    parser = LoopParser()
    
    code = """
for i in range(1, 10):
    log(i)

periods := [10, 20, 30]
for p in periods:
    check(p)
"""

    print("\n--- Testing Loop Parser ---")
    processed = parser.parse_loops(code)
    print("Processed Code:")
    print(processed)
    
    if "for i in range(1, 10):" in processed and "self.vars['i'] = i" in processed:
        print("✅ Range loop converted correctly")
    else:
        print("❌ Range loop failed")
        
    if "for p in self.vars[\"periods\"]:" in processed and "self.vars['p'] = p" in processed:
        print("✅ List loop converted correctly")
    else:
        print("❌ List loop failed")

if __name__ == "__main__":
    test_loops()
