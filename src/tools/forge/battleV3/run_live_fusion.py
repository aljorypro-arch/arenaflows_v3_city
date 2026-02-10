import asyncio
import sys
import os
import logging
import httpx
import pandas as pd
from datetime import datetime, timezone, timedelta
import colorama
from colorama import Fore, Style

# Initialize Colorama
colorama.init(autoreset=True)

# Add Project Root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

try:
    from src.tools.forge.battleV3.Judge_Sovereign_Fusion import Judge_Sovereign_Fusion
except ImportError:
    # Local import fallback
    from Judge_Sovereign_Fusion import Judge_Sovereign_Fusion

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("sovereign_live_fusion.log", encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("SovereignLive")

# CONFIGURATION
SYMBOL = "BTCUSDT"
TIMEFRAME = "15m"  # Matches our successful test
LIMIT = 200        # Candles needed for analysis

async def fetch_live_data(symbol: str, interval: str, limit: int):
    """Fetch latest klines from Binance."""
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                # Parse into DataFrame
                df = pd.DataFrame(data, columns=[
                    'open_time', 'open', 'high', 'low', 'close', 'volume',
                    'close_time', 'qav', 'num_trades', 'taker_base_vol', 'taker_quote_vol', 'ignore'
                ])
                
                # Convert types
                df['timestamp'] = pd.to_datetime(df['open_time'], unit='ms')
                df['open'] = df['open'].astype(float)
                df['high'] = df['high'].astype(float)
                df['low'] = df['low'].astype(float)
                df['close'] = df['close'].astype(float)
                df['volume'] = df['volume'].astype(float)
                
                # Drop incomplete last candle usually? 
                # For "Live" we might want the closing previous candle.
                # Binance returns the current incomplete candle as the last one.
                # We should analyze the CLOSED candle (second to last) or wait for close.
                # Constructively, strategies run on Close.
                
                return df
            else:
                logger.error(f"❌ API Error: {resp.status_code}")
                return None
        except Exception as e:
            logger.error(f"❌ Connection Error: {e}")
            return None

def print_banner():
    print(Fore.CYAN + "="*60)
    print(Fore.YELLOW + f"⚔️  SOVEREIGN LIVE FUSION - {SYMBOL} ({TIMEFRAME})")
    print(Fore.CYAN + "   Authority: Judge Sovereign Fusion (The Executive)")
    print(Fore.CYAN + "="*60)

async def main():
    print_banner()
    
    logger.info("⚖️  Awakening Judge Sovereign Fusion...")
    judge = Judge_Sovereign_Fusion()
    logger.info("✅ Judge Online. Waiting for market pulse...")
    
    last_processed_time = None
    
    while True:
        try:
            # 1. Fetch Data
            df = await fetch_live_data(SYMBOL, TIMEFRAME, LIMIT)
            
            if df is not None and not df.empty:
                # Get the last CLOSED candle (second to last in list usually)
                # But wait, we want to react AS SOON AS it closes.
                # Let's look at the generated timestamp.
                
                latest_candle = df.iloc[-1]
                closed_candle = df.iloc[-2] # The last full candle
                
                current_time = closed_candle['timestamp']
                
                # Only process if this is a new candle we haven't seen
                if last_processed_time != current_time:
                    
                    logger.info(f"🔍 Analyzing Candle: {current_time} | Close: {closed_candle['close']}")
                    
                    # Run Judge Logic on closed data
                    # We pass the whole DF but the judge analyzes the latest structure
                    # Ideally pass df excluding the active candle to avoid repainting?
                    valid_df = df.iloc[:-1].copy() 
                    
                    verdict = judge.get_verdict(valid_df)
                    
                    signal = verdict.get('signal')
                    conf = verdict.get('confidence', 0)
                    
                    # Display Verdict
                    color = Fore.WHITE
                    if signal == "BUY": color = Fore.GREEN
                    elif signal == "SELL": color = Fore.RED
                    elif signal == "WAIT": color = Fore.YELLOW
                    
                    print(f"\n{color}" + "="*40)
                    print(f"{color}📢 VERDICT: {signal} ({conf:.1f}%)")
                    print(f"{color}👉 {verdict.get('reason')}")
                    
                    if signal in ["BUY", "SELL"]:
                        print(f"{color}🎯 TP: {verdict.get('take_profit')} | ⛔ SL: {verdict.get('stop_loss')}")
                        # HERE IS WHERE YOU WOULD SEND THE ORDER TO EXCHANGE
                        # For now, we just shout it.
                        logger.info(f"ACTION REQUIRED: {signal} @ {closed_candle['close']}")
                        
                    print(f"{color}" + "="*40 + "\n")
                    
                    last_processed_time = current_time
                
                else:
                    # Waiting for next candle closure
                    # print(f"⏳ Waiting... Current Price: {latest_candle['close']}", end='\r')
                    pass
            
            # Wait before polling again
            await asyncio.sleep(10) # Check every 10 seconds
            
        except KeyboardInterrupt:
            print("\n🛑 Stopping Sovereign Live...")
            break
        except Exception as e:
            logger.error(f"❌ Runtime Error: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
