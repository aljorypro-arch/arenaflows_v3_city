import asyncio
import os
import sys

# Adjust path to import project modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.strategies.active.Judge_IctMidnight import Judge_IctMidnight
from src.court2.data_warehouse import warehouse

async def dry_run():
    print("🧪 [DRY RUN] Initializing Judge_IctMidnight...")
    # Mocking name and bus for test
    judge = Judge_IctMidnight(name="TestIctJudge", bus=None)
    await judge.setup()
    
    symbol = "BTCUSDT"
    print(f"📊 [DRY RUN] Fetching data for {symbol}...")
    
    # Ensure warehouse has data (using the CSV as source for test)
    csv_path = r"D:\videototext\flashback_data_15m.csv"
    import pandas as pd
    df = pd.read_csv(csv_path)
    df['time'] = pd.to_datetime(df['time'])
    df.set_index('time', inplace=True)
    
    # Mock warehouse to return this data
    warehouse.get_df = lambda sym, tf: df
    
    print("⚖️ [DRY RUN] Requesting Verdict...")
    import time
    start_t = time.perf_counter()
    verdict = await judge.get_verdict(symbol=symbol)
    end_t = time.perf_counter()
    
    latency = end_t - start_t
    
    print("\n" + "="*30)
    print("✅ JUDGE VERDICT RECEIVED:")
    print(f"Time Taken: {latency:.4f} seconds")
    print(f"Direction: {verdict.get('direction')}")
    print(f"Confidence: {verdict.get('confidence')}%")
    print(f"Comment: {verdict.get('comment')}")
    print("="*30)

if __name__ == "__main__":
    asyncio.run(dry_run())
