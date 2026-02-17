import argparse
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from termcolor import colored
import sys
import os

# Add project root to sys.path for direct execution
sys.path.append(os.getcwd())

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2, SwingPoint

# --- CONFIG ---
DATA_FILE = "data/flashback_data_15m.csv"

def load_data(limit_ts=None):
    print(f"📂 Loading data from {DATA_FILE}...")
    try:
        df = pd.read_csv(DATA_FILE)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        
        if limit_ts:
            limit = pd.to_datetime(limit_ts)
            df = df[df.index <= limit]
            
        return df
    except FileNotFoundError:
        print(colored("❌ CRITICAL: Data file not found!", "red"))
        return None

def analyze_v9_metrics(df):
    """
    Simulates the V9 logic on the provided dataframe slice.
    """
    print("🧠 Engaging Sovereign V9 Engine...")
    
    # 1. SwingMACD Analysis
    sm = SwingMACD_Sovereign_V2(debug=False)
    results = sm.calculate(df, output_format='dataclass', include_waves=True)
    swings = results.get('swings', [])
    context = results.get('market_context')
    
    last_price = df['close'].iloc[-1]
    
    # 2. Volume Analysis
    vol_ma = df['volume'].rolling(20).mean().iloc[-1]
    last_vol = df['volume'].iloc[-1]
    is_vol_climax = last_vol > (vol_ma * 2.0)
    
    # 3. Mother Range Logic (Reconstruction)
    # We look back for the last major wave event
    mother_range = None
    # Ideally, we'd scan the whole history, but for autopsy we look at the immediate structure
    # This is a simplified reconstruction for diagnostics
    
    return {
        "price": last_price,
        "volume": last_vol,
        "vol_ma": vol_ma,
        "is_vol_climax": is_vol_climax,
        "intent": context.market_intent,
        "trend": context.trend,
        "confidence": context.confidence,
        "swings_count": len(swings)
    }

def print_report(ts, metrics):
    print("\n" + "="*60)
    print(colored(f"💀 AUTOPSY REPORT: {ts}", "white", attrs=['bold', 'reverse']))
    print("="*60)
    
    print(f"\n🔹 Market Context:")
    print(f"   Price:        {metrics['price']:.2f}")
    print(f"   Trend:        {colored(metrics['trend'], 'green' if metrics['trend'] == 'BULLISH' else 'red')}")
    print(f"   Wave Intent:  {colored(metrics['intent'], 'yellow')}")
    print(f"   Confidence:   {metrics['confidence']*100:.1f}%")

    print(f"\n🔹 V9 Pillars Check:")
    
    # Volume
    vol_status = "✅ STRONG" if metrics['is_vol_climax'] else "❌ WEAK"
    vol_color = "green" if metrics['is_vol_climax'] else "red"
    print(f"   1. Volume ({metrics['volume']:.0f}):   {colored(vol_status, vol_color)} (Avg: {metrics['vol_ma']:.0f})")
    
    # Structure (Simplified)
    print(f"   2. Structure:     {metrics['swings_count']} Swings Detected")
    
    print("\n" + "="*60)
    print(colored("💡 DIAGNOSIS:", "cyan"))
    
    if not metrics['is_vol_climax']:
        print("   - FAILED: Volume is too low for a V9 breakout.")
    
    if "Wave 5" in metrics['intent']:
        print("   - WARNING: Wave 5 detected. Expect Reversal or Range.")
        
    print("="*60 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Sovereign V9 Autopsy')
    parser.add_argument('timestamp', nargs='+', type=str, help='Target Timestamp (YYYY-MM-DD HH:MM:SS)')
    args = parser.parse_args()
    
    # Handle timestamp with spaces
    ts_str = " ".join(args.timestamp)
    
    df = load_data(ts_str)
    if df is not None and not df.empty:
        metrics = analyze_v9_metrics(df)
        print_report(ts_str, metrics)
    else:
        print("❌ No data available for this timestamp.")
