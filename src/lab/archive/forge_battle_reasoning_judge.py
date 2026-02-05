675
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
logger = logging.getLogger("Forge_ReasoningJudge")
logger.setLevel(logging.INFO)

# ==========================================
# ⚙️ SETTINGS (Battle Configuration)
# ==========================================
# CONFIGURATION
SYMBOL = "BTCUSDT"
TIMEFRAME = "5m"
DAYS_BACK = 14  # Sovereign Decree
BUFFER_SIZE = 200 

TARGET_JUDGES = [
    "Strategy_SovereignCourt"  # ⚖️ The Protagonist
]

async def fetch_recent_data(symbol: str, interval: str, days: int):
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
                    if not batch: break
                    all_klines.extend(batch)
                    last_close_time = batch[-1][6]
                    current_start = last_close_time + 1
                    print(f"   >> {symbol}: {len(all_klines)} candles...", end='\r')
                    await asyncio.sleep(0.05)
                else: break
            except: break
                
    print(f"\n✅ {symbol}: Ready. ({len(all_klines)} candles)")
    return all_klines

async def activate_judges(bus):
    logger.info("🏛️ استدعاء المتبارين (The Court)...")
    # Load dynamically or explicitly instantiate
    
    from src.strategies.strategy_sovereign_court import Strategy_SovereignCourt
    
    judges = [Strategy_SovereignCourt("Strategy_SovereignCourt", bus)]
    
    for j in judges: 
        await j.setup()
        await j.run()
        
    logger.info(f"✨ المقاتلون: {[j.name for j in judges]}")
    return judges

class Portfolio:
    def __init__(self, initial_capital=3000, risk_per_trade=0.10, commission=0.0004):
        self.initial_capital = initial_capital
        # Individual sub-accounts
        self.accounts = {j: initial_capital for j in TARGET_JUDGES}
        self.histories = {j: [] for j in TARGET_JUDGES}
        self.positions = {j: {} for j in TARGET_JUDGES} # judge -> symbol -> pos
        self.risk_pct = risk_per_trade
        self.commission = commission

    def execute(self, judge_name, symbol, action, price, reason, timestamp):
        # We track each judge separately
        if judge_name not in self.accounts: return # Safety

        balance = self.accounts[judge_name]
        current_pos = self.positions[judge_name].get(symbol)
        
        # 1. OPEN
        if current_pos is None and action in ['BUY', 'SELL']:
            allocation = balance * self.risk_pct
            quantity = allocation / price
            cost = allocation * self.commission
            self.accounts[judge_name] -= cost
            
            self.positions[judge_name][symbol] = {
                "size": quantity, "entry_price": price, "direction": action,
                "entry_time": timestamp
            }
            print(f"   🟢 [{judge_name}] {action} {symbol} @ {price:.2f} | Reason: {reason[:50]}...")

        # 2. CLOSE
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
                
                self.accounts[judge_name] += net_pnl
                self.histories[judge_name].append({
                    "symbol": symbol, "direction": direction, "pnl": net_pnl,
                    "entry_time": current_pos['entry_time'], "exit_time": timestamp
                })
                
                self.positions[judge_name][symbol] = None
                print(f"   🔴 [{judge_name}] CLOSE {direction} | PnL: {net_pnl:.2f}")
                
                # Flip
                if action in ['BUY', 'SELL'] and action != direction:
                    self.execute(judge_name, symbol, action, price, reason, timestamp)

async def start_battle():
    print("\n" + "="*60)
    print(f"⚔️ SOVEREIGN COURT SIMULATION (Facts -> Ollama)")
    print(f"   Duration: {DAYS_BACK} Day | Target: {TARGET_JUDGES[0]}")
    print("="*60)
    
    portfolio = Portfolio()
    bus = MessageBus()
    asyncio.create_task(bus.start())
    
    judges = await activate_judges(bus)
    if not judges: return

    # 1. Fetch
    raw_klines = await fetch_recent_data("BTCUSDT", "5m", DAYS_BACK)
    
    print(f"\n🔔 SIMULATION STARTING... ({len(raw_klines)} rounds)")
    
    processed = 0
    
    for i, k in enumerate(raw_klines):
        ts = k[0]
        # Data Payload
        payload = {
            "symbol": "BTCUSDT",
            "timeframe": "5m", 
            "timestamp": datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).isoformat(),
            "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
            "is_closed": True
        }
        
        # Publish to Bus (Agents listen via on_market_ohlcv_sync)
        await bus.publish("market.ohlcv", payload, "Refboard", 1)
        
        # Manually yield to allow async agents to process bus?
        # Note: on_market_ohlcv_sync is usually async but handled immediately in current agent.py if awaited?
        # In base_agent.py, it subscribes. Bus implementation matters.
        # But here we are manually calling get_verdict anyway, BUT the 'ohlcv_data' needs to be populated.
        # Agent.run -> subscribe.
        # Bus.publish -> triggers callbacks.
        # We need to give event loop a tick.
        await asyncio.sleep(0) 
        
        current_time = datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        PROCESSED = i + 1
        
        # Buffer
        if PROCESSED < BUFFER_SIZE: continue
        if PROCESSED == BUFFER_SIZE: 
            print("🔔 Judges entering the arena...")

        # Ask Verdicts
        for judge in judges:
            try:
                # This will trigger the whole Fact Extraction -> LLM pipeline
                v = await judge.get_verdict("BTCUSDT")
                
                if v['direction'] != 'WAIT':
                     portfolio.execute(judge.name, "BTCUSDT", v['direction'], payload['close'], v['comment'], current_time)
                
                # SMART THROTTLE:
                # If the verdict comment starts with "Silent", it means Ollama was NOT called. So we can go fast.
                # If NOT "Silent", it means we just taxed the GPU/CPU with an LLM call. Rest for 5s.
                comment = v.get('comment', '')
                if not comment.startswith("Silent"):
                    print(f"   ⏳ Cooldown (LLM active)...")
                    await asyncio.sleep(5)
                
            except Exception as e:
                # logger.error(f"Error: {e}")
                pass
            
        if i % 10 == 0: print(f"   Round {i} complete...", end='\r')

    print("\n" + "="*60)
    print("🏆 FINAL SCOREBOARD")
    print("="*60)
    
    for name, balance in portfolio.accounts.items():
        pnl = balance - 3000
        pnl_pct = (pnl / 3000) * 100
        trades = len(portfolio.histories[name])
        
        print(f"🤖 {name}")
        print(f"    Balance: ${balance:.2f} | PnL: {pnl_pct:+.2f}% | Trades: {trades}")
        print("-" * 30)

    print("\n🧹 Simulation Concluded.")

if __name__ == "__main__":
    asyncio.run(start_battle())
