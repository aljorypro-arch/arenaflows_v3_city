
import asyncio
import sys
import os
import logging
import httpx
from datetime import datetime, timedelta, timezone
import pandas as pd
import math
import json

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus import MessageBus
from src.court.judge_loader import JudgeLoader

# إعداد السجلات
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger("Forge_TrendFlow")
logger.setLevel(logging.INFO)

# ==========================================
# ⚙️ SETTINGS (Single Judge Configuration)
# ==========================================
SYMBOLS = ["BTCUSDT"] 
DAYS_BACK = 7 # Test for Last 7 Days
BUFFER_SIZE = 200 # Startup buffer
SESSION_START = 0  
SESSION_END = 24   

TARGET_JUDGES = [
    "Strategy_JudgeTrendFlow" # 🦅 The Sovereign Executioner
]

async def fetch_recent_data(symbol: str, interval: str, days: int):
    """
    Fetch data for the last N days.
    """
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(days=days)
    end_time = now 
    
    logger.info(f"⏳ جلب بيانات آخر {days} أيام لرمز {symbol}...")
    
    all_klines = []
    current_start = int(start_time.timestamp() * 1000)
    final_end = int(end_time.timestamp() * 1000)
    
    async with httpx.AsyncClient() as client:
        while current_start < final_end:
            url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=1000&startTime={current_start}"
            try:
                resp = await client.get(url, timeout=10)
                if resp.status_code == 200:
                    batch = resp.json()
                    if not batch:
                        break
                    
                    all_klines.extend(batch)
                    last_close_time = batch[-1][6]
                    current_start = last_close_time + 1
                    
                    print(f"   >> {symbol}: تم جلب {len(batch)} شمعة.. (Total: {len(all_klines)})", end='\r')
                    await asyncio.sleep(0.05)
                else:
                    logger.error(f"❌ خطأ API: {resp.status_code}")
                    break
            except Exception as e:
                logger.error(f"❌ فشل الاتصال: {e}")
                break
                
    print(f"\n✅ {symbol}: اكتمل الجلب. المجموع: {len(all_klines)} شمعة.")
    return all_klines

async def activate_judges(bus):
    """تحميل القضاة."""
    # Custom loading specific to the new file location if needed, but standard loader checks 'strategies' dir
    logger.info("🏛️ استدعاء القاضي Trend Flow...")
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../strategies"))
    judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    
    selected_judges = [j for j in judges if j.name in TARGET_JUDGES]
    
    if not selected_judges:
        logger.error(f"❌ Could not find {TARGET_JUDGES} in {strategies_dir}")
        return []

    for j in selected_judges:
        await j.run()
        
    logger.info(f"✨ تم تفعيل القاضي: {[j.name for j in selected_judges]}")
    return selected_judges

class Portfolio:
    def __init__(self, initial_capital=3000, risk_per_trade=0.10, commission=0.0004):
        self.initial_capital = initial_capital
        self.balance = initial_capital
        self.risk_pct = risk_per_trade
        self.commission = commission
        
        self.positions = {}
        self.history = []
        self.judge_karma = {} 

    def execute(self, judge_name, symbol, action, price, reason, timestamp):
        pos_key = symbol 
        current_pos = self.positions.get(pos_key)
        
        # 1. OPEN NEW POSITION
        if current_pos is None and action in ['BUY', 'SELL']:
            allocation = self.balance * self.risk_pct
            quantity = allocation / price
            cost = allocation * self.commission
            self.balance -= cost
            
            self.positions[pos_key] = {
                "size": quantity, "entry_price": price, "direction": action,
                "judge": judge_name, "entry_time": timestamp
            }
            print(f"   [EXEC] {action} {symbol} @ {price:.2f} | Size: {quantity:.4f} | R: {reason}")
            
        # 2. CLOSE POSITION
        elif current_pos is not None:
            should_close = False
            if action == 'EXIT': should_close = True
            if current_pos['direction'] == 'BUY' and action == 'SELL': should_close = True
            if current_pos['direction'] == 'SELL' and action == 'BUY': should_close = True
            
            if should_close:
                entry = current_pos['entry_price']
                size = current_pos['size']
                direction = current_pos['direction']
                
                raw_pnl = (price - entry) * size if direction == 'BUY' else (entry - price) * size
                net_pnl = raw_pnl - (size * price * self.commission)
                
                self.balance += net_pnl
                self.history.append({
                    "symbol": symbol, "direction": direction, "pnl": net_pnl,
                    "entry_time": current_pos['entry_time'], "exit_time": timestamp
                })
                
                win_loss = "✅ WIN" if net_pnl > 0 else "❌ LOSS"
                print(f"   [CLOSE] {symbol} {direction} PnL: {net_pnl:+.2f}$ ({win_loss}) | Bal: {self.balance:.2f}$")
                
                self.positions[pos_key] = None
                
                if action in ['BUY', 'SELL'] and action != direction:
                    self.execute(judge_name, symbol, action, price, reason, timestamp)

async def start_lab():
    print("\n" + "="*60)
    print(f"⚡ SOVEREIGN LAB: Judge Trend Flow (Solo Test)")
    print(f"   Target: Last {DAYS_BACK} Days")
    print(f"   Capital: $3000 | Judge: {TARGET_JUDGES[0]}")
    print("="*60)
    
    portfolio = Portfolio(initial_capital=3000, risk_per_trade=0.10) # 10% Risk per trade
    bus = MessageBus()
    bus_task = asyncio.create_task(bus.start())
    
    try:
        judges = await activate_judges(bus)
        if not judges: return

        # 1. Fetch Data
        raw_klines = await fetch_recent_data("BTCUSDT", "5m", DAYS_BACK) # 5m Timeframe as verified
        
        print(f"\n⏯️ تشغيل المحاكاة... ({len(raw_klines)} شمعة)")
            
        processed_count = 0
        
        for i, k in enumerate(raw_klines):
            ts = k[0]
            # Convert to standard dictionary payload expected by bus
            payload = {
                "symbol": "BTCUSDT",
                "timeframe": "5m", 
                "timestamp": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).isoformat(),
                "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
                "is_closed": True
            }
            
            # Send to Judges
            await bus.publish("market.ohlcv", payload, "LabRunner", 1)
            await asyncio.sleep(0) 
            
            processed_count += 1
            current_time_str = datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
            current_price = payload["close"]

            # Buffer
            if processed_count < BUFFER_SIZE:
                 if processed_count % 100 == 0: print(f"   [Buffer] {processed_count}...", end='\r')
                 continue
            
            if i == BUFFER_SIZE: 
                for j in judges: await j.run()
                print("\n🔔 Buffer Complete. Judge Activated.")

            # Ask Verdict
            for judge in judges:
                try:
                    v = await judge.get_verdict("BTCUSDT")
                    action = v.get('direction', 'WAIT')
                    
                    if action not in ['WAIT', 'HOLD', 'NEUTRAL']:
                         comments = v.get('comment', '')
                         portfolio.execute(judge.name, "BTCUSDT", action, current_price, comments, current_time_str)
                          
                except Exception as e:
                    # logger.error(e)
                    pass

        print("\n" + "="*60)
        print("🏁 LAB REPORT")
        print("="*60)
        print(f"Final Balance:    ${portfolio.balance:.2f}")
        pnl_pct = ((portfolio.balance - 3000) / 3000) * 100
        print(f"Total PnL:        {pnl_pct:.2f}%")
        print(f"Total Trades:     {len(portfolio.history)}")
        wins = len([t for t in portfolio.history if t['pnl'] > 0])
        print(f"Win Rate:         {(wins/len(portfolio.history)*100) if portfolio.history else 0:.2f}%")
        print("-" * 30)
        
    finally:
        print(f"\n🧹 تم إنهاء الاختبار.")

if __name__ == "__main__":
    asyncio.run(start_lab())
