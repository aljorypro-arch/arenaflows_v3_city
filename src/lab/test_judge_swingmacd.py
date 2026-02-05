# ==============================================================================
# 🧪 Judge_Sovereign_SwingMACD - Test Script
# ==============================================================================
"""
Test script to verify Judge_Sovereign_SwingMACD functionality
"""

import pandas as pd
import numpy as np
import asyncio
from datetime import datetime, timedelta

# Mock imports for testing
class MockMarket:
    async def get_position(self, symbol):
        class Position:
            size = 0
            entry_price = 0
        return Position()

class MockBus:
    pass

class MockAgent:
    def __init__(self):
        self.name = "Judge_Sovereign_SwingMACD_Test"
        self.market = MockMarket()
        self.bus = MockBus()
        self.logger = self._setup_logger()
    
    def _setup_logger(self):
        import logging
        logger = logging.getLogger(self.name)
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger
    
    def get_df(self):
        return self.test_df
    
    async def can_i_vote(self, verdict, symbol):
        return verdict


def generate_test_data(num_candles=500):
    """Generate realistic test data"""
    np.random.seed(42)
    
    base_price = 50000
    trend = np.linspace(0, 5000, num_candles)
    noise = np.random.randn(num_candles) * 500
    
    close = base_price + trend + noise
    high = close + np.abs(np.random.randn(num_candles) * 200)
    low = close - np.abs(np.random.randn(num_candles) * 200)
    volume = np.random.randint(100, 1000, num_candles)
    
    timestamps = [datetime(2024, 1, 1) + timedelta(minutes=5*i) for i in range(num_candles)]
    
    df = pd.DataFrame({
        'timestamp': timestamps,
        'close': close,
        'high': high,
        'low': low,
        'volume': volume
    })
    
    return df


async def test_judge():
    """Test the judge with sample data"""
    print("=" * 80)
    print("🧪 TESTING Judge_Sovereign_SwingMACD")
    print("=" * 80)
    
    # Import the judge
    import sys
    import os
    
    # Add parent directory to path
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
    
    from strategies.Judge_Sovereign_SwingMACD import Judge_Sovereign_SwingMACD
    
    # Create mock agent
    mock_agent = MockAgent()
    
    # Create judge instance
    judge = Judge_Sovereign_SwingMACD(mock_agent.name, mock_agent.bus)
    judge.market = mock_agent.market
    judge.logger = mock_agent.logger
    
    # Setup
    await judge.setup()
    print("\n✅ Judge initialized successfully\n")
    
    # Generate test data
    test_df = generate_test_data(500)
    judge.test_df = test_df
    mock_agent.test_df = test_df
    judge.get_df = mock_agent.get_df
    
    print("📊 Test Data Generated:")
    print(f"   Candles: {len(test_df)}")
    print(f"   Price Range: ${test_df['close'].min():.2f} - ${test_df['close'].max():.2f}")
    print(f"   Timeframe: {test_df['timestamp'].iloc[0]} to {test_df['timestamp'].iloc[-1]}")
    
    # Test verdict generation
    print("\n" + "=" * 80)
    print("🎯 GENERATING VERDICT")
    print("=" * 80)
    
    verdict = await judge.get_verdict(symbol="BTCUSDT", my_pos=None)
    
    print(f"\n📋 Verdict Result:")
    print(f"   Direction: {verdict['direction']}")
    print(f"   Confidence: {verdict['confidence']:.2f}%")
    print(f"   Comment: {verdict['comment']}")
    
    if 'meta' in verdict:
        print(f"\n📊 Meta Information:")
        for key, value in verdict['meta'].items():
            print(f"   {key}: {value}")
    
    # Test multiple scenarios
    print("\n" + "=" * 80)
    print("🔄 TESTING MULTIPLE SCENARIOS")
    print("=" * 80)
    
    scenarios = [
        ("Early data (100 candles)", test_df.iloc[:100]),
        ("Mid data (250 candles)", test_df.iloc[:250]),
        ("Full data (500 candles)", test_df),
    ]
    
    for scenario_name, scenario_df in scenarios:
        judge.test_df = scenario_df
        verdict = await judge.get_verdict(symbol="BTCUSDT", my_pos=None)
        print(f"\n{scenario_name}:")
        print(f"   → {verdict['direction']} (Confidence: {verdict['confidence']:.0f}%)")
        print(f"   → {verdict['comment'][:80]}...")
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_judge())
