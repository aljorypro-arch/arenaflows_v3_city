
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
logger = logging.getLogger("Forge_TimeTravel")
logger.setLevel(logging.INFO)

# ==========================================
# ⚙️ SETTINGS (Sovereign Configuration)
# ==========================================
SYMBOLS = ["BTCUSDT"] # Keeping it focused on the volatility king for this test
# HISTORY_DAYS = 3 <-- DEPRECATED for this mission
TARGET_DATE = "2025-10-10" # 📅 THE DAY OF FIRE (16% Move)
BUFFER_SIZE = 750
SESSION_START = 0  # 24/7 for this stress test
SESSION_END = 24   

TARGET_JUDGES = [
    "Strategy_SovereignDerivatives",  # 🛡️ The Physics Survivor
    "Strategy_SovereignRubberBand",   # 🪢 The Mean Reverter (Leader)
    "Strategy_SovereignKeltner",      # 👮 The Warden (Volatility Breakout)
    "Strategy_SovereignStructure"     # 🏛️ The Architect (Price Action)
]

async def fetch_historical_klines(symbol: str, interval: str, target_date_str: str):
    """
    جلب بيانات يوم محدد (يوم النار).
    """
    target_dt = datetime.strptime(target_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    
    # We need buffer BEFORE the target date (e.g. 2 days prior) to warm up indicators
    start_time = target_dt - timedelta(days=2) 
    end_time = target_dt + timedelta(days=1, hours=4) # Capture the full event + aftermarket
    
    logger.info(f"⏳ جلب بيانات 'يوم القيامة' ({target_date_str}) لرمز {symbol}...")
    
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
                    
                    # Update start for next batch (last close time + 1ms)
                    last_close_time = batch[-1][6]
                    current_start = last_close_time + 1
                    
                    print(f"   >> {symbol}: تم جلب {len(batch)} شمعة.. (Total: {len(all_klines)})", end='\r')
                    await asyncio.sleep(0.1) # Rate limit kindness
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
    logger.info("🏛️ استدعاء القضاة إلى قاعة العرش...")
    # Fix path: relative to THIS script (src/lab/forge_LON_NY.py) -> goes to src/strategies
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../strategies"))
    judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    
    # تصفية القلة المختارة فقط لتوفير الموارد
    selected_judges = [j for j in judges if j.name in TARGET_JUDGES]
    
    # Activation: Must call run() to subscribe to the bus!
    for j in selected_judges:
        await j.run()
        
    logger.info(f"✨ تم تفعيل {len(selected_judges)} قضاة سياديين.")
    return selected_judges

def is_in_session(timestamp_ms):
    """
    بوابة الزمن: هل نحن في جلسة لندن/نيويورك؟
    """
    dt = datetime.fromtimestamp(timestamp_ms / 1000.0, tz=timezone.utc)
    # من الساعة 8 صباحاً حتى 22 مساءً UTC
    return SESSION_START <= dt.hour < SESSION_END

class Portfolio:
    def __init__(self, initial_capital=3000, risk_per_trade=0.10, commission=0.0004):
        self.initial_capital = initial_capital
        self.balance = initial_capital
        self.risk_pct = risk_per_trade
        self.commission = commission
        
        self.positions = {} # symbol -> {size, entry_price, direction, judge}
        self.history = []
        self.judge_karma = {} # judge -> pnl (Dollar amount)
        self.judge_weights = {} # judge -> weight (Float, starts at 1.0)
        self.banned_judges = set()

    def get_weight(self, judge_name):
        return self.judge_weights.get(judge_name, 1.0)

    def execute(self, judge_name, symbol, action, price, reason, timestamp):
        # 0. EVOLUTIONARY FILTER (The Gate)
        weight = self.get_weight(judge_name)
        # Simulation Logic: We don't BAN here aggressively, just warning.
        # But we respect the threshold.
        if weight < 0.5:
             # Just a lightweight ban logic for simulation visualization
             return 

        pos_key = symbol # Use symbol as key
        current_pos = self.positions.get(pos_key)
        
        # 1. OPEN NEW POSITION
        if current_pos is None and action in ['BUY', 'SELL']:
            # Calculate size: 10% of CURRENT balance per trade
            allocation = self.balance * self.risk_pct
            quantity = allocation / price
            
            # Commission
            cost = allocation * self.commission
            self.balance -= cost
            
            self.positions[pos_key] = {
                "size": quantity,
                "entry_price": price,
                "direction": action,
                "judge": judge_name,
                "entry_time": timestamp
            }
            print(f"   [EXEC] {action} {symbol} @ {price:.2f} | Size: {quantity:.4f} | Judge: {judge_name}")
            
        # 2. CLOSE POSITION (Flip or Exit)
        elif current_pos is not None:
            # Check if logic requires exit (Reverse signal or explicit exit)
            should_close = False
            if action == 'EXIT': should_close = True
            if current_pos['direction'] == 'BUY' and action == 'SELL': should_close = True
            if current_pos['direction'] == 'SELL' and action == 'BUY': should_close = True
            
            if should_close:
                # Calc PnL
                entry = current_pos['entry_price']
                size = current_pos['size']
                direction = current_pos['direction']
                
                raw_pnl = 0
                if direction == 'BUY':
                    raw_pnl = (price - entry) * size
                else: # SHORT
                    raw_pnl = (entry - price) * size
                    
                # Exit Commission
                exit_cost = (size * price) * self.commission
                net_pnl = raw_pnl - exit_cost
                
                self.balance += net_pnl
                self.history.append({
                    "symbol": symbol,
                    "direction": direction,
                    "entry_price": entry,
                    "exit_price": price,
                    "pnl": net_pnl,
                    "judge": current_pos['judge'],
                    "closer": judge_name,
                    "entry_time": current_pos['entry_time'],
                    "exit_time": timestamp
                })
                
                # Update Karma (Dollar PnL)
                jury = current_pos['judge']
                if jury not in self.judge_karma: self.judge_karma[jury] = 0
                self.judge_karma[jury] += net_pnl
                
                # Update Weight
                old_weight = self.get_weight(jury)
                delta = 0.05 if net_pnl > 0 else -0.05
                self.judge_weights[jury] = max(0.1, old_weight + delta)
                
                win_loss = "✅ WIN" if net_pnl > 0 else "❌ LOSS"
                print(f"   [CLOSE] {symbol} {direction} PnL: {net_pnl:+.2f}$ ({win_loss}) | Bal: {self.balance:.2f}$ | J:{jury}")
                
                self.positions[pos_key] = None
                
                # If flip, re-open immediately
                if action in ['BUY', 'SELL'] and action != direction:
                    self.execute(judge_name, symbol, action, price, reason, timestamp)


async def start_time_travel():
    print("\n" + "="*60)
    print(f"⚡ SOVEREIGN TIME TRAVEL PROTOCOL (Multi-Asset Universe)")
    print(f"   Assets: {SYMBOLS}")
    print(f"   Capital: $3000 | Risk: 10% | Commission: 0.04%")
    print("="*60)
    
    # Reset Monitor
    monitor_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "monitor.json"))
    empty_state = {"history": [], "trades": [], "weights": {}, "balance": []}
    with open(monitor_path, "w") as f: json.dump(empty_state, f)

    portfolio = Portfolio(initial_capital=3000, risk_per_trade=0.10)
    
    bus = MessageBus()
    bus_task = asyncio.create_task(bus.start())
    
    try:
        judges = await activate_judges(bus)
        
        # 1. Fetch Data for ALL Symbols
        all_candles_mix = []
        for sym in SYMBOLS:
            klines = await fetch_historical_klines(sym, "1m", TARGET_DATE)
            
            for k in klines:
                ts = k[0]
                all_candles_mix.append({
                    "ts_raw": ts,
                    "dt": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc),
                    "payload": {
                        "symbol": sym,
                        "timeframe": "1m",
                        "timestamp": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).isoformat(),
                        "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
                        "is_closed": True
                    }
                })
        
        # 2. Sort by Time (Merge Streams)
        print(f"\n🧩 Merging Time Streams... ({len(all_candles_mix)} total candles)")
        all_candles_mix.sort(key=lambda x: x["ts_raw"])
        
        processed_count = 0
        
        # Filter Session
        valid_candles_stream = [c for c in all_candles_mix if is_in_session(c["ts_raw"])]
        print(f"📉 Active Candles (In-Session): {len(valid_candles_stream)}")

        monitor_data = {"history": [], "trades": [], "weights": {j.name: [] for j in judges}, "balance": []}
        
        print(f"🎥 Streaming to: {monitor_path}")
        print("\n⏯️ تشغيل الشريط الزمني (Dual Stream)...")
            
        for i, candle in enumerate(valid_candles_stream):
            # 1. Inject Candle
            await bus.publish("market.ohlcv", candle["payload"], "TimeTraveller", 1)
            await asyncio.sleep(0) # Process
            
            processed_count += 1
            current_time_str = candle["dt"].strftime("%Y-%m-%d %H:%M")
            current_price = candle["payload"]["close"]
            current_symbol = candle["payload"]["symbol"]

            # 🎥 STREAM TO THEATER
            # Only record BTCUSDT price for the chart to avoid zigzag
            if current_symbol == "BTCUSDT":
                monitor_data["history"].append({"time": current_time_str, "price": current_price})
                monitor_data["balance"].append({"time": current_time_str, "usdt": portfolio.balance})
                
                # Weights Snapshot
                for j in judges:
                     w = portfolio.get_weight(j.name)
                     if j.name not in monitor_data["weights"]: monitor_data["weights"][j.name] = []
                     monitor_data["weights"][j.name].append(w)

                monitor_data["trades"] = portfolio.history
                
                # Write to disk periodically
                if i % 10 == 0:
                    try:
                        with open(monitor_path, "w") as f: json.dump(monitor_data, f)
                    except: pass
            
            # Buffer Load
            if processed_count < BUFFER_SIZE:
                if processed_count % 200 == 0:
                     print(f"   [Buffer Loading] {processed_count}...", end='\r')
                continue
            
            # Init Judges once
            if i == BUFFER_SIZE: 
                for j in judges: await j.run() 
                print("\n🔔 Buffer Filled. Judges Activated.")

            # Ask Judges (Specific Symbol)
            # We ONLY ask for a verdict on the Symbol that just updated
            for judge in judges:
                try:
                    v = await judge.get_verdict(current_symbol)
                    action = v.get('direction', 'WAIT')
                    
                    if action not in ['WAIT', 'HOLD', 'NEUTRAL']:
                         comments = v.get('comment', '')
                         portfolio.execute(judge.name, current_symbol, action, current_price, comments, current_time_str)
                    else:
                        # Optional: Log WAIT occasionally
                        if i % 200 == 0:
                             print(f"   💤 {judge.name} is WAITING on {current_symbol}...")
                          
                except Exception:
                    pass

        print("\n" + "="*60)
        print("🏁 FINANCIAL REPORT (Multi-Asset)")
        print("="*60)
        print(f"Final Balance:    ${portfolio.balance:.2f}")
        pnl_pct = ((portfolio.balance - 3000) / 3000) * 100
        print(f"Total PnL:        {pnl_pct:.2f}%")
        print("-" * 30)
        
    finally:
        with open(monitor_path, "w") as f: json.dump(empty_state, f)
        print(f"\n🧹 تم إغلاق النظام.")

if __name__ == "__main__":
    asyncio.run(start_time_travel())
