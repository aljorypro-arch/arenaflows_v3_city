"""Test Code Optimizer"""
import sys
sys.path.insert(0, '../..')
from src.compiler.code_optimizer import CodeOptimizer

def test_optimization():
    optimizer = CodeOptimizer()
    
    code = """
self.vars["x"] = 10 + 20
self.vars["y"] = 100 / 2
"""
    print("\n--- Testing Code Optimizer ---")
    optimized = optimizer.optimize(code)
    print("Original:")
    print(code)
    print("Optimized:")
    print(optimized)
    
    if "30.0" in optimized or "30" in optimized:
        print("✅ Addition folded")
    else:
        print("❌ Addition failed")
        
    if "50.0" in optimized or "50" in optimized:
         print("✅ Division folded")

if __name__ == "__main__":
    test_optimization()
