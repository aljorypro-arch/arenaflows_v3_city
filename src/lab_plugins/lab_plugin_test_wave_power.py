import asyncio
import pandas as pd
import httpx
import sys
import os
from typing import Dict

# Calculate project root path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

# Add project root to sys.path
sys.path.append(project_root)

from src.plugins.wave_agent.wave_engine import WaveCounterAdapter

def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if not mode or mode == 'FULL_RECONSTRUCTION':
        print("🌊 [Sovereign Wave Power Test] - جارٍ استدعاء جبروت الأمواج...")
        
        adapter = WaveCounterAdapter()
        symbol = "BTCUSDT"
        interval = "15m"
        
        # 1. Fetch live data from Binance (last 500 candles)
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=500"
        
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(url)
                if resp.status_code != 200:
                    print(f"❌ Failed to fetch data: {resp.status_code}")
                    return {}
                
                data = resp.json()
            
            # Convert data to DataFrame
            df = pd.DataFrame(data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume', 
                'close_time', 'quote_av', 'trades', 'tb_base_av', 'tb_quote_av', 'ignore'
            ])
            
            # Convert types
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
                
            print(f"✅ Fetched {len(df)} candles for {symbol} ({interval})")
            
            # 2. Run the sovereign wave engine
            print("⚙️ Analyzing price and wave structure...")
            result = adapter.count(df, interval)
            
            # 3. Display results (judgment)
            print("\n" + "="*50)
            print(f"🏛️ Wave Judge Outputs for {symbol}")
            print("="*50)
            print(f"🌊 Wave Counter: {result['wave']}")
            print(f"🌀 Current Phase: {result['phase']}")
            print(f"↗️ Direction: {result['direction']}")
            print(f"🛡️ Confidence: {result['confidence']}")
            print(f"📍 Swings Found: {result['swings_found']}")
            print("="*50)
            
            # Interpretation
            if result['direction'] == "BULLISH":
                print("🚀 Interpretation: Bullish power in play. We are in an upward trend.")
            elif result['direction'] == "BEARISH":
                print("📉 Interpretation: Bearish dominance. Structure suggests a downward move.")
            else:
                print("⚖️ Interpretation: Market is in balance or waiting.")
            
            return result
        
        except Exception as e:
            print(f"❌ Technical error during test: {e}")
            return {}
    else:
        print(f"Unknown mode: {mode}. Performing full reconstruction.")
        return run_forensic({'mode': 'FULL_RECONSTRUCTION'})

if __name__ == "__main__":
    asyncio.run(run_forensic({}))