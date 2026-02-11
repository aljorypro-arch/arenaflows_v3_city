"""Test ArenaScript V7 with real strategy"""
import sys
sys.path.insert(0, '../..')

from transpiler_v7 import ArenascriptTranspilerV7

print("="*60)
print("🧪 Testing ArenaScript V7 with GoldenWarrior.arena")
print("="*60)

# Read the real strategy
with open('../../strategies/codeArena/GoldenWarrior.arena', 'r', encoding='utf-8') as f:
    arena_code = f.read()

print("\n📄 Original ArenaScript:")
print("-"*60)
print(arena_code)
print("-"*60)

# Transpile with V7
print("\n🔄 Transpiling with V7...")
transpiler = ArenascriptTranspilerV7(use_legacy=False)

try:
    python_code = transpiler.transpile("GoldenWarrior", arena_code)
    
    print("\n✅ Transpilation successful!")
    print(f"📊 Generated {len(python_code.split(chr(10)))} lines of Python code")
    
    print("\n🐍 Generated Python Code:")
    print("="*60)
    print(python_code)
    print("="*60)
    
    # Save output
    with open('GoldenWarrior_V7.py', 'w', encoding='utf-8') as f:
        f.write(python_code)
    print("\n💾 Saved to: GoldenWarrior_V7.py")
    
except Exception as e:
    print(f"\n❌ Transpilation failed: {e}")
    import traceback
    traceback.print_exc()
