import unittest
import sys
import os
import re

# إضافة مسار المشروع الجذري للوصول للوحدات
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../"))
sys.path.append(project_root)

from src.compiler.transpiler import ArenascriptTranspiler

class TestArenascriptTranspiler(unittest.TestCase):
    def setUp(self):
        self.transpiler = ArenascriptTranspiler()

    def test_basic_assignment(self):
        """Test variable assignment syntax := """
        code = 'x := 10'
        result = self.transpiler.transpile("Test", code)
        self.assertIn('self.vars["x"] = 10', result)

    def test_string_assignment(self):
        """Test string assignment"""
        code = 'status := "ACTIVE"'
        result = self.transpiler.transpile("Test", code)
        self.assertIn('self.vars["status"] = "ACTIVE"', result)

    def test_ta_call(self):
        """Test technical analysis function calls"""
        code = 'rsi_val := ta.rsi(14)'
        result = self.transpiler.transpile("Test", code)
        self.assertIn('await self.ta.rsi(self.get_df(), 14)', result)
        self.assertIn('self.vars["rsi_val"] =', result)

    def test_atr_call(self):
        """Test the newly added ATR call"""
        code = 'atr_val := ta.atr(10)'
        result = self.transpiler.transpile("Test", code)
        self.assertIn('await self.ta.atr(self.get_df(), 10)', result)

    def test_market_access(self):
        """Test market data access"""
        code = 'close_price := close[0]'
        result = self.transpiler.transpile("Test", code)
        self.assertIn('self.get_ohlcv("close", 0)', result)

    def test_control_flow_if(self):
        """Test if-then-else translation logic with block structure"""
        code = """
        x := 20
        if x > 10 then
            intent({"action": "BUY"})
        else
            intent({"action": "WAIT"})
        """
        result = self.transpiler.transpile("Test", code)
        
        # Check that x is treated as a var
        self.assertIn('self.vars["x"] = 20', result)
        
        # Check standard python if structure
        self.assertIn('if self.vars["x"] > 10:', result)
        self.assertIn('await self.emit_intent({"action": "BUY"})', result)
        self.assertIn('else:', result)
        self.assertIn('await self.emit_intent({"action": "WAIT"})', result)

    def test_intent_function(self):
        """Test intent emission"""
        code = 'intent({"action": "SELL", "confidence": 0.9})'
        result = self.transpiler.transpile("Test", code)
        self.assertIn('await self.emit_intent({"action": "SELL", "confidence": 0.9})', result)

    def test_ignore_comments(self):
        """Test that single line and block comments are ignored"""
        code = """
        // This is a comment
        x := 5
        /* Block comment 
           should be ignored */
        y := 6
        """
        result = self.transpiler.transpile("Test", code)
        self.assertIn('self.vars["x"] = 5', result)
        self.assertIn('self.vars["y"] = 6', result)
        self.assertNotIn("This is a comment", result)
        self.assertNotIn("Block comment", result)

    def test_arabic_comment_handling(self):
        """Test handling of Arabic text in comments (should be ignored/safe)"""
        code = """
        // هذه استراتيجية تجريبية 🚀
        val := 100
        """
        result = self.transpiler.transpile("Test", code)
        self.assertIn('self.vars["val"] = 100', result)
        # Ensure no encoding errors or syntax leaks
        self.assertNotIn("هذه استراتيجية", result)

    def test_ai_ask(self):
        """Test AI bridge calls"""
        code = 'decision := ai.ask("Should I buy?")'
        result = self.transpiler.transpile("Test", code)
        self.assertIn('await self.ai.ask("Should I buy?")', result)

if __name__ == '__main__':
    unittest.main()
