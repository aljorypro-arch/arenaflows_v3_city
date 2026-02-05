
import asyncio
import sys
import os
import logging
import httpx
from datetime import datetime
import pandas as pd

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
from src.court.judge_loader import JudgeLoader

# إعداد السجلات
logging.basicConfig(level=logging.ERROR) # Only show critical info
logger = logging.getLogger("TheForge")
logger.setLevel(logging.INFO)

TARGET_TIME_STR = "2026-01-22 17:55:00"

async def fetch_history_up_to(symbol: str, interval: str, end_time_str: str, limit: int = 500):
    """جلب التاريخ حتى اللحظة المستهدفة تماماً."""
    end_dt = datetime.strptime(end_time_str, "%Y-%m-%d %H:%M:%S")
    end_ts = int(end_dt.timestamp() * 1000)
    
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}&endTime={end_ts}"
    
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        if resp.status_code == 200:
            return resp.json()
    return []

async def simulate_verdict():
    print("\n" + "="*60)
    print(f"🔥 THE FORGE: إعادة صياغة الواقع عند {TARGET_TIME_STR}")
    print("="*60)
    
    bus = MessageBus()
    judges = JudgeLoader.load_judges_from_folder("src/strategies", bus)
    
    # 1. حقن التاريخ (Backfill)
    print("⏳ جاري حقن الذاكرة التاريخية للقضاة...")
    intervals = ["1m", "5m", "15m", "1h"]
    symbol = "BTCUSDT"
    
    count = 0
    for interval in intervals:
        klines = await fetch_history_up_to(symbol, interval, TARGET_TIME_STR)
        for k in klines:
            ts = datetime.fromtimestamp(k[0] / 1000.0)
            candle_data = {
                "symbol": symbol,
                "timeframe": interval,
                "timestamp": ts.isoformat(),
                "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
                "is_closed": True
            }
            await bus.publish("market.ohlcv", candle_data, "Forge", 1)
            count += 1
            
    print(f"✅ تم حقن {count} شمعة في عقول القضاة.")
    
    # 2. الاستيقاظ (Activation)
    for judge in judges:
        # نحتاج لتفعيلهم بمعالجة الأحداث المتراكمة في الـ Bus
        # لكن الـ Bus غير متزامن، لذا سننتظر قليلاً ليتم معالجة كل الـ Queues
        await asyncio.sleep(0.5) 
    
    # 3. المحاكمة (The Trial)
    print("\n⚖️ بدء المحاكمة المستنيرة...")
    
    results = []
    
    target_judges = ["Strategy_SovereignHunterPure", "Strategy_SovereignWaveListener", "Strategy_SovereignTitan_OPTIMIZED", "Strategy_SovereignDerivatives"]
    
    for judge in judges:
        if judge.name in target_judges:
            verdict = await judge.get_verdict("BTCUSDT")
            results.append({
                "judge": judge.name,
                "verdict": verdict['direction'],
                "confidence": verdict['confidence'],
                "reason": verdict['comment']
            })
            
    # 4. النتائج
    print("\n" + "-"*60)
    print("📊 النتائج المقارنة (Enlightened Verdicts):")
    print("-"*60)
    for r in results:
        print(f"🧑‍⚖️ {r['judge']}:")
        print(f"   الحق: {r['verdict']} ({r['confidence']}%)")
        print(f"   الدليل: {r['reason']}")
        print("-" * 30)

    print("\n⚠️ قارن هذا مع قرار 17:55 القديم (المغيب):")
    print("   Hunter: BUY (85%)")
    print("   Wave:   BUY (90%)")
    print("   Titan:  WAIT")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(simulate_verdict())
