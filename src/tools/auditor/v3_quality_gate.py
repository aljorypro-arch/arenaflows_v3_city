import os
import sys
import pandas as pd
import numpy as np
from tqdm import tqdm
from datetime import datetime
from typing import List, Dict, Any

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.append(project_root)

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2, MarketContext

def audit_v3_smart_engine():
    print("============================================================")
    print("🏆 SOVEREIGN V3 QUALITY GATE - SMART WAVE AUDITOR")
    print("============================================================")

    # 1. Load Data
    data_path = os.path.join(project_root, "data", "parquet_db", "BTCUSDT_15m.parquet")
    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return

    df = pd.read_parquet(data_path)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
    
    # Use a solid window for testing
    test_df = df.tail(3000)
    print(f"📊 Loaded {len(test_df)} candles for audit.")

    # 2. Initialize V2 Engine
    engine = SwingMACD_Sovereign_V2(debug=False)
    
    # 3. Metrics Tracking
    predictions = []
    stability_tracker = {}
    
    lookahead = 20 # Number of candles to check for prediction success
    
    print("🔬 Running iterative SMART audit (Candle-by-Candle)...")
    
    start_idx = 500
    
    for i in tqdm(range(start_idx, len(test_df) - lookahead)):
        current_df = test_df.iloc[:i]
        future_df = test_df.iloc[i : i + lookahead]
        
        results = engine.calculate(current_df, output_format='dataclass')
        context: MarketContext = results.get('market_context')
        
        if not context: continue
        
        current_price = current_df['close'].iloc[-1]
        final_future = future_df['close'].iloc[-1]
        
        intent = context.market_intent
        trend = context.trend
        
        # [A] SMART BIAS LOGIC (Elliott Wave aware)
        bias = "NEUTRAL"
        
        # Rule 1: Developing Waves -> Continuation
        if "Developing" in intent:
            bias = "BULL" if trend == "BULLISH" else "BEAR"
            
        # Rule 2: Impulse Exhaustion (Wave 5 Complete) -> Reversal
        elif "Wave 5 Complete" in intent:
            bias = "BEAR" if trend == "BULLISH" else "BULL"
            
        # Rule 3: Correction Exhaustion (Wave C Complete) -> Resume Trend
        elif "Wave C Complete" in intent:
            # Wave C ends the correction, so we return to main MACD trend
            bias = "BULL" if trend == "BULLISH" else "BEAR"
            
        # Rule 4: Wave 4 Complete -> Expecting Wave 5 (Continuation)
        elif "Wave 4 Complete" in intent:
            bias = "BULL" if trend == "BULLISH" else "BEAR"

        # Determine if prediction was successful
        success = False
        pnl_pct = 0
        
        if bias == "BULL":
             success = final_future > current_price
             pnl_pct = (final_future - current_price) / current_price * 100
        elif bias == "BEAR":
             success = final_future < current_price
             pnl_pct = (current_price - final_future) / current_price * 100
        
        if bias != "NEUTRAL":
            predictions.append({
                'timestamp': current_df.index[-1],
                'bias': bias,
                'confidence': context.confidence,
                'pnl': pnl_pct,
                'success': success,
                'intent': intent
            })
        
        # [B] Stability Logic
        swings = results.get('swings', [])
        if swings:
            last_swing = swings[-1]
            st_key = str(last_swing.timestamp)
            if st_key not in stability_tracker:
                stability_tracker[st_key] = []
            stability_tracker[st_key].append(intent)

    # 4. Analyze Results
    print("\n📦 GENERATING SMART AUDIT REPORT...")
    
    pred_df = pd.DataFrame(predictions)
    if pred_df.empty:
        print("❌ No valid predictions recorded.")
        return

    total_acc = pred_df['success'].mean() * 100
    
    # Accuracy by Intent
    intent_stats = pred_df.groupby('intent')['success'].agg(['mean', 'count'])
    intent_stats['mean'] *= 100
    
    # Stability
    repaint_count = 0
    for labels in stability_tracker.values():
        if len(set(labels)) > 1:
            repaint_count += 1
    repaint_rate = (repaint_count / len(stability_tracker) * 100) if stability_tracker else 0

    # 5. Output Summary
    print("-" * 50)
    print(f"🎯 SMART TOTAL ACCURACY: {total_acc:.2f}%")
    print(f"👻 REPAINT RATE:         {repaint_rate:.2f}%")
    print(f"💰 AVG PNL PER SIGNAL:   {pred_df['pnl'].mean():.4f}%")
    print("-" * 50)
    print("\n📈 ACCURACY BY WAVE STATUS:")
    print(intent_stats.sort_values(by='mean', ascending=False))
    print("-" * 50)
    
    if total_acc > 55:
        print("👑 VERDICT: SOVEREIGN V2 IS A VALUABLE PREDICTOR")
    else:
        print("⚠️ VERDICT: V2 NEEDS MORE LOGIC CALIBRATION")

if __name__ == "__main__":
    audit_v3_smart_engine()
