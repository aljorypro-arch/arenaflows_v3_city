
import unittest
import sys
import os
import pandas as pd
import numpy as np
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from datetime import datetime

# Adjust path to find src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.strategies.active.Judge_Sovereign_V4_professional import Judge_Sovereign_V4_Professional
from src.strategies.active.Judge_Sovereign_MathV5_professional import Judge_Sovereign_MathV5_Professional
from src.strategies.active.ATTACKJudge_V3_professional import ATTACKJudge_V3_Professional

class TestSovereignStrategies(unittest.TestCase):
    
    def setUp(self):
        # Mock Market and Agent Base
        self.mock_market = MagicMock()
        # Make get_position async
        self.mock_market.get_position = AsyncMock(return_value=MagicMock(size=0))
        self.mock_bus = MagicMock()
        
        # Create Sample Data (Sine Wave for Swings)
        dates = pd.date_range(start='2024-01-01', periods=300, freq='5min')
        t = np.linspace(0, 8*np.pi, 300)
        prices = 100 + 10*np.sin(t) + np.random.normal(0, 0.5, 300) # Sine wave with noise
        
        self.df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': prices + 1,
            'low': prices - 1,
            'close': prices,
            'volume': np.random.randint(100, 1000, 300)
        })
        # Ensure 'timestamp' column is string or datetime as expected by agents
        self.df['timestamp'] = self.df['timestamp'].astype(str)
        # Ensure 'timestamp' column is string or datetime as expected by agents
        self.df['timestamp'] = self.df['timestamp'].astype(str)

    def test_judge_v4_init_and_verdict(self):
        """Test V4 Professional Initialization and Verdict"""
        print("\n🌊 Testing Judge V4 Professional...")
        agent = Judge_Sovereign_V4_Professional(name="Judge_V4", bus=self.mock_bus)
        agent.market = self.mock_market
        agent.get_df = MagicMock(return_value=self.df)
        agent.chronos = None # Bypass Chronos
        
        # Populate deque for BaseAgent internal checks
        agent.ohlcv_data['timestamp'].append(self.df['timestamp'].iloc[-1])
        
        # Run Setup
        asyncio.run(agent.setup())
        agent.chronos = None 
        
        # Run Verdict
        verdict = asyncio.run(agent.get_verdict("BTCUSDT"))
        print(f"V4 Verdict: {verdict}")
        
        self.assertIn('direction', verdict)
        self.assertIn('confidence', verdict)
        self.assertEqual(verdict['source'], 'SOVEREIGN_V4')

    def test_math_v5_init_and_verdict(self):
        """Test Math V5 Professional Initialization and Verdict"""
        print("\n📐 Testing Math V5 Professional...")
        agent = Judge_Sovereign_MathV5_Professional(name="Math_V5", bus=self.mock_bus)
        agent.market = self.mock_market
        agent.get_df = MagicMock(return_value=self.df)
        agent.chronos = None # Bypass Chronos
        
        # Populate deque for BaseAgent internal checks
        agent.ohlcv_data['timestamp'].append(self.df['timestamp'].iloc[-1])

        # Run Setup
        asyncio.run(agent.setup())
        agent.chronos = None
        
        # Run Verdict
        verdict = asyncio.run(agent.get_verdict("BTCUSDT"))
        print(f"V5 Verdict: {verdict}")
        
        # Allow WAIT verdict but check structure
        self.assertIn('direction', verdict)
        if verdict['direction'] != 'WAIT':
             self.assertTrue(verdict['verdict_id']) # Check UUID generation

    def test_attack_v3_init_and_verdict(self):
        """Test ATTACK V3 Professional Initialization and Verdict"""
        print("\n⚔️ Testing ATTACK V3 Professional...")
        agent = ATTACKJudge_V3_Professional(name="Attack_V3", bus=self.mock_bus)
        agent.market = self.mock_market
        agent.get_df = MagicMock(return_value=self.df)
        agent.chronos = None # Bypass Chronos
        
        # Populate deque for BaseAgent internal checks
        agent.ohlcv_data['timestamp'].append(self.df['timestamp'].iloc[-1])
        
        # Run Setup
        asyncio.run(agent.setup())
        agent.chronos = None
        
        # Run Verdict
        verdict = asyncio.run(agent.get_verdict("BTCUSDT"))
        print(f"V3 Verdict: {verdict}")
        
        self.assertIn('direction', verdict)
        self.assertIn('confidence', verdict)

if __name__ == '__main__':
    unittest.main()
