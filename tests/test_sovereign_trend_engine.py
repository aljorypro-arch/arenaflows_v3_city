"""
Sovereign Trend Engine Integration Test
"""
import sys
import os
import logging
import pandas as pd

# -------------------------------------------------------------------
# Configuration & Path Setup
# -------------------------------------------------------------------
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.libraries.indicators.TrendEngine.sovereign_trend_engine import SovereignTrendEngine
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4

# Sovereign Rule 021 - Logging Protocol
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("TestTrendEngine")


def test_downtrend_scenario() -> None:
    """
    Test the SovereignTrendEngine against a DOWNTREND dataset.
    Extracts 'bias' and 'fatigue_index' from SwingMACD_Sovereign_V4.
    """
    csv_path: str = r"D:\SovereignCanvas\arenaflows_v2_city\data\data_csv_test_jude\BTCUSDT\15m\BTCUSDT_15m_DOWNTREND.csv"
    
    if not os.path.exists(csv_path):
        logger.error(f"Dataset not found at: {csv_path}")
        return

    logger.info(f"Loading market data from {csv_path}")
    df: pd.DataFrame = pd.read_csv(csv_path)

    # Ensure required baseline columns exist 
    df.columns = [col.lower() for col in df.columns]
    
    if 'close' not in df.columns or 'high' not in df.columns or 'low' not in df.columns:
        logger.error("Missing critical OHLCV columns in DataFrame.")
        return

    logger.info("Initializing SwingMACD_Sovereign_V4 to generate 'bias' and 'fatigue_index'...")
    swing_macd = SwingMACD_Sovereign_V4()
    
    # Process the entire DataFrame to identify Swings natively
    output: dict = swing_macd.calculate(df.copy(), output_format='dataclass')
    swings: list = output.get('swings', [])
    
    # Initialize Sovereign Event Columns
    df['fvg'] = 0
    df['bos'] = 0
    df['chop_state'] = 0
    
    logger.info("Deriving historical market context for each candle...")
    
    for i in range(len(df)):
        current_swings = [s for s in swings if s.index <= i]
        if len(current_swings) >= 2:
            context = swing_macd._derive_market_state(current_swings)
            
            # Sovereign Precision Bias Mapping
            numeric_bias: float = 0.0
            
            # 1. Direct Trend Logic
            if context.bias == "BULLISH":
                numeric_bias = 1.0
            elif context.bias == "BEARISH":
                numeric_bias = -1.0
                
            # 2. Continuation Variants
            elif context.bias == "CONTINUATION":
                numeric_bias = 1.0 if context.trend == "BULLISH" else -1.0
                
            # 3. Nuanced Variants (Pullback & Weakening)
            elif context.bias == "PULLBACK":
                numeric_bias = -0.5 if context.trend == "BULLISH" else 0.5
            elif context.bias == "WEAKENING":
                numeric_bias = -0.5 if context.trend == "BULLISH" else 0.5
            elif context.bias == "REVERSAL_LIKELY":
                numeric_bias = -1.0 if context.trend == "BULLISH" else 1.0
            elif context.bias == "NEUTRAL":
                numeric_bias = 0.0
            
            df.at[i, 'bias'] = numeric_bias
            df.at[i, 'fatigue_index'] = context.fatigue_index
            
            # Simulate Sovereign Events for testing purposes
            # (In production, these come from Uranus or the Judge)
            if i % 15 == 0:
                df.at[i, 'fvg'] = -1  # Bearish FVG injection
            if i % 25 == 0:
                df.at[i, 'bos'] = -1  # Bearish BOS injection
            if "COIL" in context.sovereign_alert:
                df.at[i, 'chop_state'] = 1

    logger.info("Context features generated successfully. Handing over to SovereignTrendEngine...")

    engine = SovereignTrendEngine()
    df = engine.detect_regime(df)
    
    logger.info("=== TREND ENGINE OUTPUT (LAST 10 CANDLES) ===")
    for i in range(max(0, len(df) - 10), len(df)):
        row = df.iloc[i]
        msg: str = engine.speak(row)
        score: float = row['trend_score']
        bias_val: float = row['bias']
        fatigue_val: float = row['fatigue_index']
        logger.info(f"Candle [{i}]: {msg} | Bias: {bias_val} | Fatigue: {fatigue_val:.2f} | Pure Score: {score:.2f}")

    # --- 👑 MULTI-TIMEFRAME CONFLUENCE TEST ---
    logger.info("\n=== 👑 SOVEREIGN ALIGNMENT TEST (MTF) ===")
    # Mocking 1H and 4H data frames with Bearish settings to match 15m
    df_1h = pd.DataFrame({'direction': ['DOWN'], 'regime': ['TREND']})
    df_4h = pd.DataFrame({'direction': ['DOWN'], 'regime': ['TREND']})
    
    confluence_dict = {
        '15m': df,
        '1h': df_1h,
        '4h': df_4h
    }
    
    alignment = engine.evaluate_confluence(confluence_dict)
    logger.info(f"Alignment State: {alignment['state']}")
    logger.info(f"Alignment Score: {alignment['score']}")
    if alignment['score'] == -100:
         logger.info("💥 SOVEREIGN SHORT APPROVED! Market is bleeding across all timelines.")
         
    logger.info("Test execution completed successfully.")


if __name__ == '__main__':
    test_downtrend_scenario()
