"""
Test Suite for ArenaScript V7 Enhancements
اختبارات شاملة للتطويرات الخمسة

الملف: tests/test_arenascript_v7.py
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from pattern_engine import SmartPatternEngine, ContextManager
from error_reporter import SmartErrorReporter
from type_inferencer import TypeInferencer, ArenaType
from async_optimizer import AsyncOptimizer, AsyncCall
from function_parser import FunctionParser
from transpiler_v7 import ArenascriptTranspilerV7


class TestPatternEngine:
    """Test #1: Advanced Pattern Engine"""
    
    def test_simple_assignment(self):
        engine = SmartPatternEngine()
        context = {'defined_vars': set()}
        
        result, error = engine.process_line('rsi_val := ta.rsi(close, 14)', context)
        
       assert error is None, f"Error was: {error}"
        # Pattern matches function call assignment
        assert 'self.vars["rsi_val"]' in result, f"Result was: {result}"
        print(f"✅ Test 1.1 Passed: Function assignment pattern - {result[:60]}...")
    
    def test_dict_assignment(self):
        engine = SmartPatternEngine()
        context = {'defined_vars': set()}
        
        result, error = engine.process_line('config := {"threshold": 30}', context)
        
        assert error is None, f"Error was: {error}"
        assert 'self.vars["config"]' in result, f"Result was: {result}"
        print(f"✅ Test 1.2 Passed: Dict assignment - {result[:50]}...")
    
    def test_list_assignment(self):
        engine = SmartPatternEngine()
        context = {'defined_vars': set()}
        
        result, error = engine.process_line('periods := [7, 14, 21]', context)
        
        assert error is None, f"Error was: {error}"
        assert '[7, 14, 21]' in result, f"Result was: {result}"
        print(f"✅ Test 1.3 Passed: List assignment - {result[:50]}...")


class TestErrorReporter:
    """Test #2: Enhanced Error Reporting"""
    
    def test_error_report_generation(self):
        reporter = SmartErrorReporter()
        
        code = """Strategy "Test"
Timeframe: 15m

rsi := ta.rsi(close, 14)
verdict(action="BUY")
"""
        
        report = reporter.report(
            "SyntaxError",
            5,
            'verdict(action="BUY")',
            code,
            "verdict() expects a dict"
        )
        
        assert "SyntaxError" in report
        assert "Line 5" in report
        assert "Suggestion" in report
        print("✅ Test 2.1 Passed: Error report generation")


class TestTypeInferencer:
    """Test #3: Type Inference"""
    
    def test_numeric_inference(self):
        inferencer = TypeInferencer()
        
        assert inferencer.infer_type("42") == ArenaType.INT
        assert inferencer.infer_type("3.14") == ArenaType.FLOAT
        assert inferencer.infer_type("ta.rsi(close, 14)") == ArenaType.FLOAT
        print("✅ Test 3.1 Passed: Numeric type inference")
    
    def test_string_inference(self):
        inferencer = TypeInferencer()
        
        assert inferencer.infer_type('"BUY"') == ArenaType.STRING
        assert inferencer.infer_type("'SELL'") == ArenaType.STRING
        print("✅ Test 3.2 Passed: String type inference")
    
    def test_bool_inference(self):
        inferencer = TypeInferencer()
        
        assert inferencer.infer_type("rsi < 30") == ArenaType.BOOL
        assert inferencer.infer_type("True") == ArenaType.BOOL
        print("✅ Test 3.3 Passed: Boolean type inference")


class TestAsyncOptimizer:
    """Test #4: Async Optimization"""
    
    def test_batch_detection(self):
        optimizer = AsyncOptimizer()
        
        lines = [
            'self.vars["rsi"] = await self.ta.rsi(self.get_df(), close, 14)',
            'self.vars["ema"] = await self.ta.ema(self.get_df(), close, 21)',
            'self.vars["macd"] = await self.ta.macd(self.get_df(), close)',
        ]
        
        optimized = optimizer.optimize_code_block(lines)
        
        # Should batch into asyncio.gather()
        optimized_str = '\n'.join(optimized)
        assert 'asyncio.gather' in optimized_str
        print("✅ Test 4.1 Passed: Async batching")
    
    def test_speedup_estimate(self):
        optimizer = AsyncOptimizer()
        
        calls = [
            AsyncCall("rsi", "ta", "rsi", "close, 14"),
            AsyncCall("ema", "ta", "ema", "close, 21"),
            AsyncCall("sma", "ta", "sma", "close, 50"),
        ]
        
        speedup = optimizer.estimate_speedup(calls)
        assert speedup == 3.0
        print("✅ Test 4.2 Passed: Speedup estimation")


class TestFunctionParser:
    """Test #5: Functions Support"""
    
    def test_function_parsing(self):
        parser = FunctionParser()
        
        code = """
function is_oversold(rsi_val, threshold):
    return rsi_val < threshold

rsi := ta.rsi(close, 14)
if is_oversold(rsi, 30):
    verdict({"action": "BUY"})
"""
        
        functions, code_clean = parser.parse_functions(code)
        
        assert "is_oversold" in functions
        assert len(functions["is_oversold"].params) == 2
        print("✅ Test 5.1 Passed: Function parsing")
    
    def test_function_generation(self):
        parser = FunctionParser()
        
        code = """
function is_oversold(rsi_val, threshold):
    return rsi_val < threshold
"""
        
        functions, _ = parser.parse_functions(code)
        func = functions["is_oversold"]
        
        python_code = parser.generate_python_function(func)
        
        assert "def is_oversold" in python_code
        assert "rsi_val" in python_code
        assert "threshold" in python_code
        print("✅ Test 5.2 Passed: Python function generation")


class TestIntegration:
    """Integration Tests: Full transpilation"""
    
    def test_simple_strategy(self):
        transpiler = ArenascriptTranspilerV7(use_legacy=False)
        
        code = """
Strategy "TestStrategy"
Timeframe: 15m

rsi := ta.rsi(close, 14)

if rsi < 30:
    verdict({"action": "BUY", "confidence": 0.9})
elif rsi > 70:
    verdict({"action": "SELL", "confidence": 0.9})
else:
    verdict({"action": "WAIT"})
"""
        
        result = transpiler.transpile("TestStrategy", code)
        
        assert "class Strategy_TestStrategy" in result
        assert "async def get_verdict" in result
        assert "V7 Enhanced" in result
        print("✅ Test 6.1 Passed: Simple strategy transpilation")
    
    def test_functions_strategy(self):
        transpiler = ArenascriptTranspilerV7(use_legacy=False)
        
        code = """
Strategy "FunctionStrategy"
Timeframe: 15m

function is_oversold(value, threshold):
    return value < threshold

rsi := ta.rsi(close, 14)

if is_oversold(rsi, 30):
    verdict({"action": "BUY", "confidence": 0.9})
"""
        
        result = transpiler.transpile("FunctionStrategy", code)
        
        assert "def is_oversold" in result
        assert "self.is_oversold" in result
        print("✅ Test 6.2 Passed: Functions strategy transpilation")


def run_all_tests():
    """تشغيل كل الاختبارات"""
    print("="*60)
    print("🧪 ArenaScript V7 Test Suite")
    print("="*60)
    
    try:
        # Test 1: Pattern Engine
        print("\n📝 Test 1: Advanced Pattern Engine")
        test1 = TestPatternEngine()
        test1.test_simple_assignment()
        test1.test_dict_assignment()
        test1.test_list_assignment()
        
        # Test 2: Error Reporter
        print("\n❌ Test 2: Enhanced Error Reporting")
        test2 = TestErrorReporter()
        test2.test_error_report_generation()
        
        # Test 3: Type Inferencer
        print("\n🔢 Test 3: Type Inference")
        test3 = TestTypeInferencer()
        test3.test_numeric_inference()
        test3.test_string_inference()
        test3.test_bool_inference()
        
        # Test 4: Async Optimizer
        print("\n⚡ Test 4: Async Optimization")
        test4 = TestAsyncOptimizer()
        test4.test_batch_detection()
        test4.test_speedup_estimate()
        
        # Test 5: Function Parser
        print("\n🔧 Test 5: Functions Support")
        test5 = TestFunctionParser()
        test5.test_function_parsing()
        test5.test_function_generation()
        
        # Test 6: Integration
        print("\n🔄 Test 6: Integration Tests")
        test6 = TestIntegration()
        test6.test_simple_strategy()
        test6.test_functions_strategy()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
