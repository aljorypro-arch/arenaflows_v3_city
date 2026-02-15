import asyncio
import pandas as pd
import sys
import os

# FORCE PROJECT ROOT TO BE IN PATH
PROJECT_ROOT = "D:/SovereignCanvas/arenaflows_v2_city"
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)
print(f"✅ Added Project Root: {PROJECT_ROOT}")

# --- MOCK PANDAS_TA ---
# AIBridge imports pandas_ta, but we don't need it for this SwingMACD autopsy.
# We mock it to prevent ModuleNotFoundError.
from types import ModuleType
class MockPandasTA(ModuleType):
    def __getattr__(self, key):
        return lambda *args, **kwargs: None 
sys.modules['pandas_ta'] = MockPandasTA('pandas_ta')
print("✅ Mocked pandas_ta for autopsy environment.")
# ----------------------

from src.strategies.active.Judge_Sovereign_V2_Fighter import Strategy_Judge_Sovereign_V2_Fighter
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2
from src.core.bus import MessageBus

async def run_autopsy():
    print("🔬 Starting Flashback Autopsy...")
    
    # 1. Load Data
    data_path = os.path.join(PROJECT_ROOT, "data", "flashback_data_15m.csv")
    if not os.path.exists(data_path):
        print(f"❌ Flashback data not found: {data_path}")
        return

    df = pd.read_csv(data_path)
    # Essential Unit Fix (ms vs s)
    if 'timestamp' not in df.columns and 'time' in df.columns:
         df['timestamp'] = pd.to_datetime(df['time']).astype(int) // 10**6
    
    if 'timestamp' in df.columns:
        # Force unit='ms' to avoid nanosecond confusion (Source of 1970 bug)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        # We don't need to set index for the loop based approach immediately, 
        # but good for consistency.
    
    print(f"📂 Loaded {len(df)} candles from Flashback period.")
    
    # 2. Setup Judge
    bus = MessageBus() # Dummy bus
    judge = Strategy_Judge_Sovereign_V2_Fighter("Fighter_Autopsy", bus)
    await judge.setup()
    
    # 3. Simulate Candle-by-Candle
    # We want to match the Bull Run Canvas logic:
    # Warmup = 200 candles.
    # Simulation Start = Index 200.
    
    warmup_size = 200
    start_idx = warmup_size
    
    if len(df) <= warmup_size:
        print(f"⚠️ Data length ({len(df)}) is less than warmup ({warmup_size}). adjusting start_idx.")
        start_idx = 50
    
    print(f"\n🕵️‍♂️ Replaying the Simulation (idx {start_idx} to {len(df)})...")
    
    signals_found = 0
    # Loop through the simulation period, feeding progressively
    for i in range(start_idx, len(df) + 1):
        current_slice = df.iloc[:i].copy()
        # Ensure timestamp column availability for the judge
        # The judge effectively calls self.get_df(), so we mock it.
        
        # current_time is just for log display
        current_time = current_slice.iloc[-1]['timestamp'] if 'timestamp' in current_slice else current_slice.iloc[-1]['time']
        
        # Inject dataframe into judge manually (mocking get_df)
        judge.get_df = lambda: current_slice
        
        # 💉 INJECT INTERNAL STATE
        # BaseAgent needs ohlcv_data['timestamp'] to be populated for can_i_vote()
        candle_data = current_slice.iloc[-1].to_dict()
        # Mock timestamp deque which is expected to be list-like
        judge.ohlcv_data['timestamp'].append(current_time)
        judge.ohlcv_data['close'].append(candle_data['close'])
        
        # Mock latest_candle for sanity
        judge.latest_candle = candle_data
        
        verdict = await judge.get_verdict(symbol="BTCUSDT", my_pos={"side": "NONE"})
        
        direction = verdict.get('direction')
        confidence = verdict.get('confidence', 0)
        comment = verdict.get('comment', '')
        
        if direction != "HOLD" and direction != "WAIT":
            print(f"➤ {current_time} | 🚨 SIGNAL: {direction} | Conf: {confidence:.2f} | Reason: {comment}")
            signals_found += 1
        else:
            # 🕵️‍♂️ INNER THOUGHT REVEALED
            # We want to see WHY he said HOLD.
            # Example: "HOLD | Conf: 0.20 | Reason: Scanning for Elite Signals..."
            print(f"  {current_time} | ⚪ {direction}   | Conf: {confidence:.2f} | Reason: {comment}")
            
    print(f"\n📊 Autopsy Result: Found {signals_found} valid signals in the flashback period.")

if __name__ == "__main__":
    asyncio.run(run_autopsy())
