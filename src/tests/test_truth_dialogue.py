import unittest
import sys
import os
import asyncio

# إضافة مسار المشروع الجذري
sys.path.append("d:/SovereignCanvas/arenaflows_v2_city")

from src.court.judicial_vault import JudicialVault
from src.core.ai_bridge import AIBridge
from src.core.bus import MessageBus

class TestTruthAndDialogue(unittest.TestCase):
    def setUp(self):
        self.bus = MessageBus()
        self.vault = JudicialVault("Vault", self.bus, db_path=":memory:")
        self.ai = AIBridge()

    def test_truth_layer_bullish(self):
        """Test Truth Layer: Detect valid bullish claim"""
        market_data = {"open": 100, "close": 105} # Market is UP
        statement = "Buying opportunity, market is bullish"
        
        loop = asyncio.get_event_loop()
        score = loop.run_until_complete(self.vault.verify_truth(statement, market_data))
        
        self.assertEqual(score, 1.0, "Should confirm truth for valid bullish claim")

    def test_truth_layer_liar(self):
        """Test Truth Layer: Detect FALSE claim"""
        market_data = {"open": 100, "close": 95} # Market is DOWN
        statement = "Buying opportunity, market is bullish" # Claim is UP
        
        loop = asyncio.get_event_loop()
        score = loop.run_until_complete(self.vault.verify_truth(statement, market_data))
        
        self.assertEqual(score, 0.0, "Should detect lie (Claim UP vs Market DOWN)")

    def test_dialogue_structure(self):
        """Test Dialogue Layer: Ensure structured JSON response"""
        loop = asyncio.get_event_loop()
        response = loop.run_until_complete(self.ai.ask("Should I BUY now?"))
        
        self.assertIsInstance(response, dict, "Response must be a Dictionary")
        self.assertIn("verdict", response)
        self.assertIn("reasoning", response)
        self.assertIn("evidence", response)
        self.assertEqual(response["verdict"], "BUY", "Should infer BUY from prompt")

if __name__ == '__main__':
    unittest.main()
