import asyncio
import pandas as pd
import sys
import os
import math

# Project Root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math

async def main():
    print("⏳ Running Math Logic Sanity Check...")
    judge = Judge_Sovereign_Math()
    
    # Mock some data (or fetch 1 batch)
    # Let's just create a dummy DF with a trend
    data = {
        'open': [100 + i for i in range(200)],
        'high': [102 + i for i in range(200)],
        'low': [98 + i for i in range(200)],
        'close': [101 + i for i in range(200)],
        'volume': [1000 for _ in range(200)],
        'time': pd.date_range("2026-01-01", periods=200, freq="5min")
    }
    df = pd.DataFrame(data)
    
    # Inject DF into judge
    judge.get_df = lambda: df
    
    # Run verdict
    print("⚖️ Getting Verdict (this calls analyze_structure_v2)...")
    try:
        verdict = await judge.get_verdict("BTCUSDT")
    except Exception as e:
        print(f"❌ CRASH in get_verdict: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n--- FINAL VERDICT ---")
    print(verdict)
    print("---------------------\n")

if __name__ == "__main__":
    asyncio.run(main())
