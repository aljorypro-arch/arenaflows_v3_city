
import asyncio
import sys
import os
import logging
import httpx
from datetime import datetime, timedelta, timezone
import pandas as pd
import json

# إضافة مسار المشروع (Root)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
# Import the EXTENDED Judge
from src.strategies.Judge_Sovereign_Extended import Judge_Sovereign_Extended

# إعداد السجلات
logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s:%(message)s')
logger = logging.getLogger("Battle_Extended")

# ==========================================
# ⚙️ SETTINGS
# ==========================================
SYMBOL = "BTCUSDT"
TIMEFRAME = "5m"
DAYS_BACK = 5 # تكفي 5 أيام للتجربة
BUFFER_SIZE = 200 

async def fetch_recent_data(symbol: str, interval: str, days: int):
    # (نفس دالة الجلب السابقة - اختصاراً للكود سنعتمد على أن البيانات موجودة أو نجلبها بسرعة)
    # لنسرع العملية، سنستخدم البيانات المحلية إذا وجدت، أو نجلبها
    dump_file = os.path.join(os.path.dirname(__file__), "battle_data_dump.json")
    if os.path.exists(dump_file):
        with open(dump_file, "r") as f:
            print("🚀 Loading local data dump...")
            return json.load(f)
            
    # Fallback to fetch if not found (Demo code brevity)
    return []

class MockMarket:
    def __init__(self, portfolio, judge_name):
        self.portfolio = portfolio
        self.judge_name = judge_name
    async def get_position(self, symbol):
        pos_data = self.portfolio.positions[self.judge_name].get(symbol)
        class PositionObj:
            def __init__(self, size):
                self.size = abs(size)
                self.amount = size 
        if pos_data:
            return PositionObj(pos_data['size'] if pos_data['direction'] == 'BUY' else -pos_data['size'])
        return PositionObj(0.0)

class Portfolio:
    def __init__(self, initial_capital=1000):
        self.initial_capital = initial_capital
        self.accounts = {"Judge_Sovereign_V3": initial_capital} # Keep key same for compat
        self.positions = {"Judge_Sovereign_V3": {}} 

    def execute(self, judge_name, symbol, action, price, reason, timestamp):
        # We process execution but we care mainly about the LOGS here
        pass

async def start_battle_extended():
    print("\n" + "="*60)
    print(f"🧪 SOVEREIGN EXTENDED BATTLE (Discovery Mode)")
    print(f"   Testing: P_Ratio Sequence & Custom Chatter")
    print("="*60)
    
    portfolio = Portfolio()
    bus = MessageBus()
    asyncio.create_task(bus.start())
    
    # استخدام القاضي المطور
    judge = Judge_Sovereign_Extended("Judge_Sovereign_V3", bus)
    judge.market = MockMarket(portfolio, judge.name)
    await judge.run()
    
    # Load Data
    raw_klines = await fetch_recent_data(SYMBOL, TIMEFRAME, DAYS_BACK)
    if not raw_klines:
        print("❌ No Data Found. Run battle_v3.py first to fetch data.")
        return

    print(f"\nrunning {len(raw_klines)} candles...")
    
    # LOG FILE for Discovery
    log_file_path = os.path.join(os.path.dirname(__file__), "extended_discovery.log")
    with open(log_file_path, "w", encoding="utf-8") as f:
        f.write(f"EXTENDED DISCOVERY LOG - {datetime.now()}\n")
        f.write("-" * 80 + "\n")
    
    for i, k in enumerate(raw_klines):
        ts = k[0]
        payload = {
            "symbol": SYMBOL, "timeframe": TIMEFRAME, 
            "timestamp": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).isoformat(),
            "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
            "is_closed": True
        }
        
        await bus.publish("market.ohlcv", payload, "Refboard", 1)
        await asyncio.sleep(0)
        
        current_time = datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        
        if i + 1 >= BUFFER_SIZE:
             try:
                 v = await judge.get_verdict(SYMBOL)
                 comment = v.get('comment', '')
                 
                 # نحفظ في اللوج فقط إذا كان هناك تعليق مثير للاهتمام
                 # أو نحفظ آخر 100 سطر للتجربة
                 # سنحفظ الكل لنرى التسلسل
                 
                 with open(log_file_path, "a", encoding="utf-8") as lf:
                     lf.write(f"[{current_time}] {comment}\n")
                     
                 if "SQUEEZE" in comment:
                     print(f"🔥 SQUEEZE at {current_time} | {comment}")
             
             except Exception as e:
                 print(f"Error: {e}")

        if i % 200 == 0: print(f"   Processed {i}...", end='\r')

    print(f"\n💾 Log Saved: {log_file_path}")
    print("Done.")

if __name__ == "__main__":
    try:
        print("Starting battle_extended...", flush=True)
        asyncio.run(start_battle_extended())
    except Exception as e:
        import traceback
        traceback.print_exc()
        with open("error_log.txt", "w") as f:
            f.write(traceback.format_exc())
