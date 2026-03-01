import asyncio
import os
import sys
from typing import Dict

import polars as pl
from src.core.bus import MessageBus, ArenaEvent
from src.agents.oracle_agent import OracleAgent
import logging

# Setup logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("TestRunner")

def run_forensic(context: Dict) -> Dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    # Add project root to sys.path
    if project_root not in sys.path:
        sys.path.append(project_root)
    
    bus = MessageBus()
    oracle = OracleAgent("OracleSage", bus)

    async def run_test():
        # Start the message bus in background (very important!)
        bus_task = asyncio.create_task(bus.start())
        
        await oracle.setup()

        print("\n" + "="*50)
        print("🧠 بدء اختبار شامل لقدرات العراف (Oracle Comprehensive Test)")
        print("="*50 + "\n")

        # --- WARMUP PHASE ---
        print("🔥 جاري التسخين (Feeding Warmup Data)...")
        for i in range(10):
            await bus.publish("market.ohlcv", {"timestamp": i * 60, "open": 100, "high": 100, "low": 100, "close": 100}, sender="WARMUP")
        await asyncio.sleep(0.1)

        # --- سيناريو 1: ضربة الملك (CRT) ---
        print("🧪 1. اختبار نمط 'ضربة الملك' (CRT)...")
        # Shallow bearish candle
        await bus.publish("market.ohlcv", {"timestamp": 1000, "open": 100, "high": 105, "low": 90, "close": 92}, sender="TEST")
        # Inside candle
        await bus.publish("market.ohlcv", {"timestamp": 1060, "open": 93, "high": 98, "low": 94, "close": 96}, sender="TEST")
        # Bullish engulfing pattern (strike)
        await bus.publish("market.ohlcv", {"timestamp": 1120, "open": 96, "high": 110, "low": 95, "close": 108}, sender="TEST")
        await asyncio.sleep(0.5)

        # --- سيناريو 2: تمركز صناع السوق (Bullish Order Block) ---
        print("\n🧪 2. اختبار تمركز صناع السوق (Bullish OB)...")
        # Need at least 5 candles to activate logic
        # Bearish candle (potential block)
        await bus.publish("market.ohlcv", {"timestamp": 1180, "open": 108, "high": 109, "low": 100, "close": 102}, sender="TEST")
        # Strong green candle (breakout) to break previous high
        await bus.publish("market.ohlcv", {"timestamp": 1240, "open": 102, "high": 120, "low": 102, "close": 118}, sender="TEST")
        await asyncio.sleep(0.5)

        # Check if order blocks were detected
        if oracle.order_blocks:
            print(f"✅ تم رصد {len(oracle.order_blocks)} بلوك! (Order Block Detected)")
            print(f"   التفاصيل: {oracle.order_blocks[-1]}")
        else:
            print("❌ لم يتم رصد البلوك.")

        # --- سيناريو 3: سحب السيولة (Judas Swing) ---
        print("\n🧪 3. اختبار سحب السيولة (Judas Swing)...")
        # Define swing low - need a pattern of high -> low -> high
        # Candle 1
        await bus.publish("market.ohlcv", {"timestamp": 1300, "open": 118, "high": 119, "low": 110, "close": 115}, sender="TEST")
        # Swing low candle (pivot)
        await bus.publish("market.ohlcv", {"timestamp": 1360, "open": 115, "high": 116, "low": 105, "close": 112}, sender="TEST")  # Low 105
        # Candle 3 (confirming swing low)
        await bus.publish("market.ohlcv", {"timestamp": 1420, "open": 112, "high": 115, "low": 108, "close": 114}, sender="TEST")
        
        await asyncio.sleep(0.1)  # Allow oracle to process the swing low

        # Now... candle that siphons liquidity and closes above the low (105)
        # Open 114, Low 100 (breaks 105), Close 106 (returns above it)
        await bus.publish("market.ohlcv", {"timestamp": 1480, "open": 114, "high": 115, "low": 100, "close": 106}, sender="TEST")
        await asyncio.sleep(0.5)

        # --- سيناريو 4: تحول الهيكلية (MSS) ---
        print("\n🧪 4. اختبار تحول الهيكلية (MSS)...")
        # We have a high at 120 (from the block candle)
        # Candle breaks the high and closes above it
        await bus.publish("market.ohlcv", {"timestamp": 1540, "open": 106, "high": 125, "low": 105, "close": 122}, sender="TEST")
        await asyncio.sleep(0.5)

        if oracle.trend == "BULLISH":
            print(f"✅ الأوراكل يعلن: الاتجاه {oracle.trend} (MSS Confirmed)")
        else:
            print(f"❌ الأوراكل لا يزال: {oracle.trend}")

        print("\n" + "="*50)
        print("🏁 انتهى الاختبار.")
        print("="*50)

        await bus.stop()
        await bus_task

    asyncio.run(run_test())

if __name__ == "__main__":
    run_forensic(context={})