"""Simple test for ArenaScript V7 modules"""
import sys
sys.path.insert(0, '../..')

print("="*60)
print("🧪 ArenaScript V7 Quick Test")
print("="*60)

# Test 1: Pattern Engine
print("\n📝 Test 1: Pattern Engine")
try:
    from pattern_engine import SmartPatternEngine
    engine = SmartPatternEngine()
    result, error = engine.process_line('rsi := ta.rsi(close, 14)', {'defined_vars': set()})
    assert 'self.vars["rsi"]' in result
    print(f"✅ Pattern Engine works! Result: {result[:70]}")
except Exception as e:
    print(f"❌ Pattern Engine failed: {e}")

# Test 2: Error Reporter
print("\n❌ Test 2: Error Reporter")
try:
    from error_reporter import SmartErrorReporter
    reporter = SmartErrorReporter()
    report = reporter.report("TestError", 10, "test line", "full code", "test message")
    assert "TestError" in report
    print("✅ Error Reporter works!")
except Exception as e:
    print(f"❌ Error Reporter failed: {e}")

# Test 3: Type Inferencer
print("\n🔢 Test 3: Type Inferencer")
try:
    from type_inferencer import TypeInferencer, ArenaType
    inferencer = TypeInferencer()
    assert inferencer.infer_type("42") == ArenaType.INT
    assert inferencer.infer_type("3.14") == ArenaType.FLOAT
    assert inferencer.infer_type('"BUY"') == ArenaType.STRING
    print("✅ Type Inferencer works!")
except Exception as e:
    print(f"❌ Type Inferencer failed: {e}")

# Test 4: Async Optimizer
print("\n⚡ Test 4: Async Optimizer")
try:
    from async_optimizer import AsyncOptimizer
    optimizer = AsyncOptimizer()
    lines = [
        'self.vars["rsi"] = await self.ta.rsi(df, close, 14)',
        'self.vars["ema"] = await self.ta.ema(df, close, 21)',
    ]
    optimized = optimizer.optimize_code_block(lines)
    result_str = '\n'.join(optimized)
    assert 'asyncio.gather' in result_str
    print("✅ Async Optimizer works! (batching detected)")
except Exception as e:
    print(f"❌ Async Optimizer failed: {e}")

# Test 5: Function Parser
print("\n🔧 Test 5: Function Parser")
try:
    from function_parser import FunctionParser
    parser = FunctionParser()
    code = """
function test_func(a, b):
    return a + b
"""
    functions, _ = parser.parse_functions(code)
    assert "test_func" in functions
    print("✅ Function Parser works!")
except Exception as e:
    print(f"❌ Function Parser failed: {e}")

# Test 6: Transpiler V7
print("\n🔄 Test 6: Transpiler V7")
try:
    from transpiler_v7 import ArenascriptTranspilerV7
    transpiler = ArenascriptTranspilerV7(use_legacy=False)
    code = """
Strategy "Test"
Timeframe: 15m

rsi := ta.rsi(close, 14)
if rsi < 30:
    verdict({"action": "BUY"})
"""
    result = transpiler.transpile("Test", code)
    assert "class Strategy_Test" in result
    print("✅ Transpiler V7 works!")
    print(f"   Generated {len(result.split(chr(10)))} lines of Python code")
except Exception as e:
    print(f"❌ Transpiler V7 failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("✅ ALL MODULES TESTED!")
print("="*60)
