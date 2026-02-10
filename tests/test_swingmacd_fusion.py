import sys
import os
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("FusionTest")

# Add Project Root to Path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)

# Append specific library path for direct imports if needed
lib_path = os.path.join(project_root, 'src', 'libraries', 'indicators', 'swingmacd')
sys.path.append(lib_path)

try:
    from src.libraries.indicators.swingmacd.swingmacd_fusion import SwingMACD_Fusion
except ImportError:
    # Try direct import if running from different context
    from swingmacd_fusion import SwingMACD_Fusion

def generate_dummy_data(rows=200):
    """Generate synthetic OHLCV data for testing."""
    dates = [datetime.now() - timedelta(hours=i) for i in range(rows)]
    dates.reverse()
    
    close = 100 + np.cumsum(np.random.randn(rows))
    high = close + np.abs(np.random.randn(rows))
    low = close - np.abs(np.random.randn(rows))
    open_p = close + np.random.randn(rows) * 0.5
    volume = np.abs(np.random.randn(rows) * 1000)
    
    df = pd.DataFrame({
        'timestamp': dates,
        'open': open_p,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    })
    return df

def test_fusion_engine():
    """Run the Fusion Engine test."""
    logger.info("🧪 Starting Fusion Engine Test...")
    
    # 1. Generate Data
    df = generate_dummy_data(300)
    logger.info(f"📊 Generated {len(df)} candles of dummy data.")
    
    # 2. Initialize Engine
    try:
        fusion = SwingMACD_Fusion()
        logger.info("✅ Engine Initialized Successfully.")
    except Exception as e:
        logger.error(f"❌ Failed to initialize engine: {e}")
        return
    
    # 3. Run Calculation
    try:
        start_time = datetime.now()
        decision = fusion.calculate(df)
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds() * 1000
        
        logger.info("✅ Calculation Complete.")
        logger.info(f"⏱️  Duration: {duration:.2f}ms")
    except Exception as e:
        logger.error(f"❌ Calculation failed: {e}")
        return
    
    # 4. Validate Output
    if decision:
        logger.info("="*40)
        logger.info("🔮 FUSION DECISION HOLOGRAPH")
        logger.info("="*40)
        logger.info(f"Signal:       {decision.signal}")
        logger.info(f"Confidence:   {decision.confidence:.1f}%")
        logger.info(f"Primary Trend: {decision.primary_trend}")
        logger.info(f"Wave Context:  {decision.wave_context}")
        logger.info(f"Market Intent: {decision.market_intent}")
        logger.info(f"Warnings:      {decision.warnings}")
        logger.info(f"Next Target:   {decision.next_target}")
        logger.info("="*40)
        
        assert decision.signal in ["STRONG_BUY", "BUY", "NEUTRAL", "SELL", "STRONG_SELL", "CAUTION"]
        assert 0 <= decision.confidence <= 100
        logger.info("🎯 Assertions Passed.")
    else:
        logger.error("❌ No decision returned.")

if __name__ == "__main__":
    test_fusion_engine()
