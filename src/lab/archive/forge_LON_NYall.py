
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
logger = logging.getLogger("Forge_Council")
logger.setLevel(logging.INFO)

# ==========================================
# ⚙️ SETTINGS (Sovereign Configuration)
# ==========================================
SYMBOLS = ["BTCUSDT"] 
TARGET_DATE = "2025-10-10" # 📅 THE CRASH (Judgment Day)
BUFFER_SIZE = 750
SESSION_START = 0
SESSION_END = 24

# Threshold for Consensus
CONSENSUS_THRESHOLD = 2.0 

TARGET_JUDGES = [
    "Strategy_SovereignDerivatives",  # Weight ~1.6
    "Strategy_SovereignRubberBand",   # Weight ~1.1
    "Strategy_SovereignKing",         # 👑 THE KING (New Ruler)
    "Strategy_SovereignKeltner",      # Weight ~1.0
    "Strategy_SovereignStructure"     # Weight ~1.0
]

async def fetch_historical_klines(symbol: str, interval: str, target_date_str: str):
    target_dt = datetime.strptime(target_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    # We need significant history for Daily Swings (King's Memory)
    start_time = target_dt - timedelta(days=60) 
    end_time = target_dt + timedelta(days=1, hours=4)
    
    logger.info(f"⏳ جلب بيانات 'يوم القيامة' ({target_date_str}) + 60 يوم تاريخ لرمز {symbol}...")
    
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
                    if not batch: break
                    all_klines.extend(batch)
                    last_close_time = batch[-1][6]
                    current_start = last_close_time + 1
                    print(f"   >> {symbol}: تم جلب {len(batch)} شمعة.. (Total: {len(all_klines)})", end='\r')
                    await asyncio.sleep(0.01)
                else: break
            except Exception: break
                
    print(f"\n✅ {symbol}: اكتمل الجلب. المجموع: {len(all_klines)} شمعة.")
    return all_klines

class MockMarket:
    def __init__(self, klines_1m):
        # klines_1m is list of [ts, o, h, l, c, v, ...]
        self.raw_data = klines_1m
        self.current_ts = 0
        self.daily_candles = self._precompute_daily()

    def _precompute_daily(self):
        """Resample 1m klines to 1d klines efficiently."""
        if not self.raw_data: return []
        
        df = pd.DataFrame(self.raw_data, columns=['ts', 'o', 'h', 'l', 'c', 'v', '6', '7', '8', '9', '10', '11'])
        df['ts'] = pd.to_numeric(df['ts'])
        df['dt'] = pd.to_datetime(df['ts'], unit='ms')
        df.set_index('dt', inplace=True)
        
        # Numeric conversion
        for col in ['o', 'h', 'l', 'c', 'v']:
            df[col] = pd.to_numeric(df[col])

        # Resample 1D
        daily = df.resample('1D').agg({
            'o': 'first',
            'h': 'max',
            'l': 'min',
            'c': 'last',
            'v': 'sum',
            'ts': 'first' # start timestamp
        }).dropna()
        
        # Convert to list of dicts for Agents
        candles = []
        for index, row in daily.iterrows():
            candles.append({
                "timestamp": int(row['ts']),
                "open": row['o'],
                "high": row['h'],
                "low": row['l'],
                "close": row['c'],
                "volume": row['v']
            })
        return candles

    async def get_candles(self, symbol, timeframe, limit=100):
        if timeframe == '1d':
            # Filter candles that are FULLY PROCESSED (Before current_ts)
            # We assume a daily candle is complete if its next day has started?
            # Or if its timestamp + 24h < current_ts?
            # Ideally, we only return candles whose END time is <= current_ts
            # But here we just return candles with ts < current_ts_day_start
            
            # Simple check: Return all daily candles where timestamp < current_ts
            # This means we only see PAST days. Today is not returned (which matches King's logic of needing closed candles)
            valid = [c for c in self.daily_candles if c['timestamp'] < self.current_ts]
            return valid[-limit:]
        return []

async def activate_judges(bus, mock_market=None):
    logger.info("🏛️ استدعاء القضاة إلى قاعة العرش...")
    strategies_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../strategies"))
    judges = JudgeLoader.load_judges_from_folder(strategies_dir, bus)
    selected_judges = [j for j in judges if j.name in TARGET_JUDGES]
    
    for j in selected_judges:
        if mock_market:
            j.market = mock_market # 💉 INJECT EYES
            # Also inject into self.context if they use that
            j.context = mock_market 
            
        await j.run()
    return selected_judges

def is_in_session(timestamp_ms):
    return True # Always open for this test

class SovereignPortfolio:
    """
    محفظة سيادية موحدة (Unified Sovereign Portfolio).
    يتاجر فقط عند "الإجماع" (Consensus).
    """
    def __init__(self, initial_capital=3000, risk_per_trade=0.10, commission=0.0004):
        self.initial_capital = initial_capital
        self.balance = initial_capital
        self.risk_pct = risk_per_trade
        self.commission = commission
        
        self.positions = {} # symbol -> {size, entry_price, direction}
        self.history = []
        
        # Judge Weights (Sovereign Defaults)
        self.weights = {
            "Strategy_SovereignDerivatives": 1.6,
            "Strategy_SovereignRubberBand": 1.1,
            "Strategy_SovereignKing": 10.0, # 👑 The King's Authority (Ready to Rule)
            "Strategy_SovereignKeltner": 1.0,
            "Strategy_SovereignStructure": 1.0
        }

    def execute_council_decision(self, symbol, final_verdict, price, timestamp, consensus_score):
        """
        تنفيذ قرار المجلس الموحد.
        """
        action = final_verdict
        # Logic:
        # If BUY/SELL -> Check if we can open
        # If EXIT -> Close if open
        # If WAIT -> Do nothing (unless we need to flip?)
        
        pos = self.positions.get(symbol)
        
        # 1. OPEN (Consensus Reached)
        if pos is None and action in ['BUY', 'SELL']:
            allocation = self.balance * self.risk_pct
            quantity = allocation / price
            cost = allocation * self.commission
            self.balance -= cost
            
            self.positions[symbol] = {
                "size": quantity, "entry_price": price, "direction": action, "entry_time": timestamp
            }
            print(f"   ⚖️ [COUNCIL EXEC] {action} {symbol} @ {price:.2f} | Score: {consensus_score:.1f}")

        # 2. CLOSE (Exit or Flip)
        elif pos is not None:
            should_close = False
            if action == 'EXIT': should_close = True
            if pos['direction'] == 'BUY' and action == 'SELL': should_close = True
            if pos['direction'] == 'SELL' and action == 'BUY': should_close = True
            
            if should_close:
                entry = pos['entry_price']
                size = pos['size']
                direction = pos['direction']
                
                raw_pnl = (price - entry) * size if direction == 'BUY' else (entry - price) * size
                exit_cost = (size * price) * self.commission
                net_pnl = raw_pnl - exit_cost
                
                self.balance += net_pnl
                win_loss = "✅ WIN" if net_pnl > 0 else "❌ LOSS"
                print(f"   ⚖️ [COUNCIL CLOSE] {symbol} {direction} PnL: {net_pnl:+.2f}$ ({win_loss}) | Bal: {self.balance:.2f}$")
                
                self.history.append({
                    "symbol": symbol, "pnl": net_pnl, "direction": direction, "time": timestamp
                })
                self.positions[symbol] = None
                
                # Flip Re-entry
                if action in ['BUY', 'SELL'] and action != direction:
                    self.execute_council_decision(symbol, action, price, timestamp, consensus_score)


async def start_council_session():
    print("\n" + "="*60)
    print(f"🏛️ SOVEREIGN COUNCIL SIMULATION (Consensus Mode)")
    print(f"   Symbol: {SYMBOLS[0]} | Date: {TARGET_DATE}")
    print(f"   Threshold: {CONSENSUS_THRESHOLD} (Requires Agreement)")
    print("="*60)
    
    # Reset Monitor
    monitor_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "monitor_council.json"))
    empty_state = {"history": [], "trades": [], "balance": []}
    with open(monitor_path, "w") as f: json.dump(empty_state, f)

    portfolio = SovereignPortfolio()
    bus = MessageBus()
    asyncio.create_task(bus.start())
    
    try:
        # Fetch Data (Only BTC for simplicity as per request)
        klines = await fetch_historical_klines(SYMBOLS[0], "1m", TARGET_DATE)
        
        # 🧠 Initialize Sovereign Memory (MockMarket)
        mock_market = MockMarket(klines)

        judges = await activate_judges(bus, mock_market)
        
        candles = []
        for k in klines:
            ts = k[0]
            candles.append({
                "ts_raw": ts,
                "dt": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc),
                "payload": {
                    "symbol": SYMBOLS[0], "timeframe": "1m", 
                    "timestamp": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).isoformat(),
                    "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
                    "is_closed": True
                }
            })
        
        # Filter Session
        # We need to process ALL candles to update indicators, but we only TRADE on TARGET_DATE
        target_start_dt = datetime.strptime(TARGET_DATE, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        target_start_ts = target_start_dt.timestamp() * 1000
        
        logger.info("🎬 تشغيل الشريط الزمني (Fast Forwarding History)...")
        
        processed_count = 0
        monitor_data = {"history": [], "trades": [], "balance": []}
        
        for i, candle in enumerate(candles):
            # Inject Candle (Essential for Indicators)
            await bus.publish("market.ohlcv", candle["payload"], "TimeTraveller", 1)
            
            # Fast Forward Check
            if candle["ts_raw"] < target_start_ts:
                # Just warm up, don't sleep, don't trade
                if i % 1000 == 0: print(f"   ⏩ Warming Up History... {candle['dt'].date()}", end='\r')
                continue

            # ==========================================
            # 🔴 LIVE SIMULATION STARTS HERE
            # ==========================================
            await asyncio.sleep(0) # Yield for processing
            processed_count += 1
            
            current_time_str = candle["dt"].strftime("%Y-%m-%d %H:%M")
            current_price = candle["payload"]["close"]

            # Monitor Update
            if i % 5 == 0:
                monitor_data["history"].append({"time": current_time_str, "price": current_price})
                monitor_data["balance"].append({"time": current_time_str, "usdt": portfolio.balance})
                monitor_data["trades"] = portfolio.history
                try:
                    with open(monitor_path, "w") as f: json.dump(monitor_data, f)
                except: pass

            # 💉 UPDATE KING'S TIME
            mock_market.current_ts = candle["ts_raw"]

            if processed_count < BUFFER_SIZE:
                if processed_count % 200 == 0: print(f"   [Buffer Loading] {processed_count}...", end='\r')
                continue
            
            if i == BUFFER_SIZE: 
                for j in judges: await j.run()
                print("\n🔔 Council In Session.")

            # ---------------------------
            # 🗳️ THE VOTING PROCESS
            # ---------------------------
            votes = {"BUY": 0.0, "SELL": 0.0, "WAIT": 0.0, "EXIT": 0.0}
            reasons = []
            
            for judge in judges:
                try:
                    v = await judge.get_verdict(SYMBOLS[0])
                    direction = v.get('direction', 'WAIT')
                    weight = portfolio.weights.get(judge.name, 1.0)
                    
                    votes[direction] += weight
                    # reasons.append(f"{judge.name[9:]}:{direction}")
                except: pass
            
            # Determine Winner
            # 1. Check Consensus
            buy_score = votes["BUY"]
            sell_score = votes["SELL"]
            exit_score = votes["EXIT"] # Exit usually overrides if high enough, but here acts as a vote
            
            final_action = "WAIT"
            winning_score = 0.0
            
            # Priority Logic:
            # If absolute Buy vs Sell difference > Threshold
            
            if buy_score >= CONSENSUS_THRESHOLD and buy_score > sell_score:
                final_action = "BUY"
                winning_score = buy_score
            elif sell_score >= CONSENSUS_THRESHOLD and sell_score > buy_score:
                final_action = "SELL"
                winning_score = sell_score
            elif exit_score >= (CONSENSUS_THRESHOLD * 0.8): # Exit needs less vote usually
                final_action = "EXIT"
                winning_score = exit_score
            
            # Execution
            if final_action != "WAIT":
                # Ensure we don't spam open the same trade
                portfolio.execute_council_decision(SYMBOLS[0], final_action, current_price, current_time_str, winning_score)
            
            # Log Wait occasionally
            elif i % 300 == 0:
                 summary = f"B:{buy_score:.1f} S:{sell_score:.1f}"
                 print(f"   ⚖️ Council Waiting... ({summary})")
        
        print("\n" + "="*60)
        print("🏁 COUNCIL FINANCIAL REPORT")
        print("="*60)
        print(f"Final Balance:    ${portfolio.balance:.2f}")
        pnl_pct = ((portfolio.balance - 3000) / 3000) * 100
        print(f"Total PnL:        {pnl_pct:.2f}%")
        print("-" * 30)
        
    finally:
        with open(monitor_path, "w") as f: json.dump(empty_state, f)
        print(f"\n🧹 تم رفع الجلسة.")

if __name__ == "__main__":
    asyncio.run(start_council_session())
