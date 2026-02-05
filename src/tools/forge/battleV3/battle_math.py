
import asyncio
import sys
import os
import logging
import pandas as pd
from datetime import datetime, timezone
import random

# Root Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

# Asyncio Windows Fix
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
from src.strategies.active.Judge_Sovereign_Math import Judge_Sovereign_Math

# Logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger("Battle_Math")

# Mock classes
class MockMarket:
    def __init__(self):
        self.portfolio = type('obj', (object,), {'positions': {'Judge_Sovereign_Math': {}}})
    async def get_position(self, symbol):
        return type('obj', (object,), {'size': 0.0, 'amount': 0.0})

async def start_battle_math():
    print("\n" + "="*60)
    print(f"📐 SOVEREIGN MATH BATTLE (Al-Wetra Protocol)")
    print(f"   Testing: Vector Analysis & Skip Logic")
    print("="*60)
    
    bus = MessageBus()
    judge = Judge_Sovereign_Math("Judge_Sovereign_Math", bus)
    judge.market = MockMarket()
    
    # 1. Create Synthetic Data (Uptrend with noise)
    # We need enough data for MACD (26+ bars) and Judge Safety (50+ bars)
    print("Generating Synthetic Wave Data...")
    data = []
    start_ts = 1600000000000
    
    # Warmup: 100 bars of random noise around 1000 to stabilize indicators
    for i in range(100):
        ts = start_ts + (i * 300000)
        base = 1000
        noise = random.uniform(-2, 2)
        data.append({
            'timestamp': ts,
            'open': base + noise - 1,
            'high': base + noise + 2,
            'low': base + noise - 2,
            'close': base + noise,
            'volume': 1000
        })

    # Pattern: 0: Low -> High (Skip 0) -> Higher High (Skip 1) -> Highest (Skip 2)
    # We append this AFTER the warmup
    pattern = [0, 10, 20, 30, 40, 50, 40, 30, 40, 60, 70, 80, 70, 60, 80, 100, 110, 120]
    last_ts = data[-1]['timestamp']
    
    for i, p_change in enumerate(pattern):
        ts = last_ts + ((i + 1) * 300000)
        current_price = 1000 + p_change
        
        # Make a candle
        data.append({
            'timestamp': ts,
            'open': current_price - 2,
            'high': current_price + 5, # The Highs are what we care about
            'low': current_price - 5,
            'close': current_price,
            'volume': 1500 + (i * 10) # Increasing volume
        })
        
    df = pd.DataFrame(data)
    # Judge usually fetches data internally, but for this test we force-feed or ensure get_df works.
    # Since Judge_Sovereign_V3 uses self.data_cache (via BaseAgent/Strategy), we need to populate it.
    
    # We will "Inject" data by mocking the get_df method or by publishing to bus if the agent listens.
    # Easier: Just override get_df for this instance
    judge.get_df = lambda symbol=None: df
    
    print("Running Calculation...")
    verdict = await judge.get_verdict("BTCUSDT")
    
    with open("math_verdict.txt", "w", encoding="utf-8") as f:
        f.write("📝 Verdict Comment:\n")
        f.write(verdict['comment'] + "\n")
        f.write(f"🚦 Direction: {verdict.get('direction', 'HOLD')}\n")
        if 'stop_loss' in verdict:
            f.write(f"🛑 Stop Loss: {verdict['stop_loss']:.2f}\n")
        
        f.write("\n🧠 Sovereign Dual-Core Analysis (Tanaqod + Velocity):\n")
        if 'math_data' in verdict:
            md = verdict['math_data']
            f.write(f"   > Prev Impulse: W={md['wetra_prev']:.2f} | V={md['vel_prev']:.2f}\n")
            f.write(f"   > Weak Impulse: W={md['wetra_weak']:.2f} | V={md['vel_weak']:.2f}\n")
            f.write(f"   ----------------------------------------\n")
            f.write(f"   > Wetra Ratio:  {md['ratio_wetra']:.2f} ({'WEAK' if md['ratio_wetra'] < 0.9 else 'STRONG'})\n")
            f.write(f"   > Velocity Rat: {md['ratio_vel']:.2f}   ({'CRASH' if md['ratio_vel'] < 0.8 else 'OK'})\n")
            f.write(f"   ----------------------------------------\n")
            f.write(f"   > Reversal Active: {md['reversal_active']}\n")
        else:
            f.write("   No math data found.\n")

    print("\nDone. Results written to math_verdict.txt")

if __name__ == "__main__":
    asyncio.run(start_battle_math())
