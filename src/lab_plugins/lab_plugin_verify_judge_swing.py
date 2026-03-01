import asyncio
import sys
import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from typing import Dict

# Path handling
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Imports
from src.agents.Judge_Sovereign_Swing import Judge_Sovereign_Swing
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign
from src.core.message_bus import MockBus

class MockMarket:
    """Mock Market for injecting Parquet data into the agent."""
    def __init__(self, data_15m: pd.DataFrame, data_5m: pd.DataFrame):
        self.data_15m = data_15m
        self.data_5m = data_5m
    
    async def get_candles(self, symbol: str, timeframe: str, limit: int) -> pd.DataFrame:
        if timeframe == '15m':
            return self.data_15m.tail(limit)
        return self.data_5m.tail(limit)

def load_parquet_data(symbol: str = "BTCUSDT", limit: int = 500) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Load real data from Parquet DB for accurate simulation.
    
    Args:
        symbol (str): Trading pair to load data for.
        limit (int): Number of candles to load.
        
    Returns:
        tuple[pd.DataFrame, pd.DataFrame]: 15m and 5m candle dataframes.
    """
    base_path = os.path.join(project_root, 'data', 'parquet_db')
    
    file_15m = os.path.join(base_path, f"{symbol}_15m.parquet")
    file_5m = os.path.join(base_path, f"{symbol}_5m.parquet")
    
    if not os.path.exists(file_15m) or not os.path.exists(file_5m):
        raise FileNotFoundError(f"Missing data files in {base_path}")
        
    df_15m = pd.read_parquet(file_15m).tail(limit)
    df_5m = pd.read_parquet(file_5m).tail(limit)
    
    # Ensure timestamp column exists
    for df in [df_15m, df_5m]:
        if 'timestamp' not in df.columns and isinstance(df.index, pd.DatetimeIndex):
            df['timestamp'] = df.index
            
    return df_15m, df_5m

async def run_forensic(context: Dict) -> Dict:
    """
    Run forensic analysis based on the provided context.
    
    Args:
        context (dict): Context dictionary containing mode and other parameters.
        
    Returns:
        dict: Result of the forensic analysis.
    """
    # Default to FULL_RECONSTRUCTION if no mode is specified
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    try:
        print("🔬 STARTING VERIFICATION: Judge_Sovereign_Swing (Real Data)")
        
        # 1. Load real data from Parquet DB
        df_15m, df_5m = load_parquet_data("BTCUSDT", limit=500)
        
        print(f"   Loaded 15m: {len(df_15m)} candles (Last: {df_15m['timestamp'].iloc[-1]})")
        print(f"   Loaded 5m: {len(df_5m)} candles (Last: {df_5m['timestamp'].iloc[-1]})")

        # 2. Initialize Judge_Sovereign_Swing with MockBus
        bus = MockBus()
        judge = Judge_Sovereign_Swing("Judge_Sovereign", bus)
        
        # Inject market data into the judge
        judge.market = MockMarket(df_15m, df_5m)
        
        def mock_get_df(symbol: str, timeframe: str, limit: int) -> pd.DataFrame:
            if timeframe == '15m': return df_15m.tail(limit)
            return df_5m.tail(limit)
        
        judge.get_df = mock_get_df
    
        # 3. Setup and get verdict
        await judge.setup()
        print("⚖️ Analyzing Market Context & Asking for Verdict...")
        verdict = await judge.get_verdict("BTCUSDT")
        
        result = {
            "date": datetime.now(),
            "direction": verdict['direction'],
            "confidence": f"{verdict['confidence']}%",
            "comment": verdict['comment']
        }
        
        print("\n📝 VERDICT REPORT:")
        for key, value in result.items():
            print(f"   {key.ljust(15)}: {value}")
        
        return result
    
    except Exception as e:
        print(f"\n❌ Verification Failed: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

if __name__ == "__main__":
    asyncio.run(run_forensic({}))