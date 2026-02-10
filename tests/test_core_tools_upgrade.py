
import unittest
import sys
import os
import asyncio
from unittest.mock import MagicMock, AsyncMock
import pandas as pd
import numpy as np

# Adjust path to find src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

class TestCoreAndToolsUpgrade(unittest.TestCase):
    
    def test_battle_v3_judge_import_and_init(self):
        """Test BattleV3 Judge can be imported and initialized"""
        print("\n⚔️ Testing BattleV3 Judge Upgrade...")
        
        # Add battleV3 path to sys.path to mimic tool execution
        battle_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/tools/forge/battleV3'))
        if battle_path not in sys.path: sys.path.append(battle_path)
        
        try:
            # Dynamic import to test the file specifically
            # It's inside src.tools.forge.battleV3
            from src.tools.forge.battleV3.Judge_Sovereign_V3 import Judge_Sovereign_V3
            
            mock_bus = MagicMock()
            agent = Judge_Sovereign_V3(name="BattleJudge", bus=mock_bus)
            agent.market = MagicMock()
            agent.market.get_position = AsyncMock(return_value=MagicMock(size=0))
            
            # Setup should initialize engine
            asyncio.run(agent.setup())
            
            self.assertTrue(hasattr(agent, 'engine'), "Engine not initialized in BattleJudge")
            print("✅ BattleV3 Judge initialized V14 Engine successfully.")
            
        except ImportError as e:
            self.fail(f"Failed to import/init BattleJudge: {e}")
        except Exception as e:
            self.fail(f"Error in BattleJudge: {e}")

    def test_agent_core_swing_analysis(self):
        """Test BaseAgent get_swing_analysis uses V14"""
        print("\n🧠 Testing Agent Core Swing Analysis...")
        
        from src.core.agent import BaseAgent
        
        # Create a concrete class to test BaseAgent methods
        class ConcreteAgent(BaseAgent):
            async def setup(self): pass
            async def get_verdict(self): return {}
            
        mock_bus = MagicMock()
        agent = ConcreteAgent(name="TestAgent", bus=mock_bus)
        
        # Mock Data
        dates = pd.date_range(start='2024-01-01', periods=100, freq='5min')
        prices = np.sin(np.linspace(0, 10, 100)) * 10 + 100
        df = pd.DataFrame({
            'timestamp': dates.astype(str),
            'open': prices,
            'high': prices + 1,
            'low': prices - 1,
            'close': prices,
            'volume': 1000
        })
        
        agent.get_df = MagicMock(return_value=df)
        agent.ohlcv_data['timestamp'].append(df['timestamp'].iloc[-1]) # Populate for internal check
        
        # Run Analysis
        # This will trigger the updated get_swing_analysis code
        analysis = agent.get_swing_analysis()
        
        print(f"Analysis Result: {analysis}")
        
        self.assertIn('market_intent', analysis)
        self.assertIn('trend', analysis)
        self.assertNotEqual(analysis['market_intent'], "UNKNOWN", "Should return valid analysis if V14 works")

if __name__ == '__main__':
    unittest.main()
