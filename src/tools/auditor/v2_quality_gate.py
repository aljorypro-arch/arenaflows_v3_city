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

def audit_v2_engine():
    print("============================================================")
    print("🏆 SOVEREIGN V2 QUALITY GATE - AUDIT ENGINE")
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
    
    # Use a solid window for testing (e.g., 3000 candles)
    test_df = df.tail(3000)
    print(f"📊 Loaded {len(test_df)} candles for audit.")

    # 2. Initialize V2 Engine
    engine = SwingMACD_Sovereign_V2(debug=False)
    
    # 3. Metrics Tracking
    predictions = []
    stability_tracker = {} # (time) -> list of labels over time
    
    lookahead = 20 # Number of candles to check for prediction success
    
    print("🔬 Running iterative audit (Candle-by-Candle)...")
    
    # We start with some minimum data (e.g. 500 candles)
    start_idx = 500
    
    for i in tqdm(range(start_idx, len(test_df) - lookahead)):
        current_df = test_df.iloc[:i]
        future_df = test_df.iloc[i : i + lookahead]
        
        # Calculate V2 at current point
        results = engine.calculate(current_df, output_format='dataclass')
        context: MarketContext = results.get('market_context')
        
        if not context: continue
        
        # Debugging: Print first few iterations
        if i < start_idx + 5:
             print(f"\n[DEBUG] Iter {i}: Trend={context.trend}, Wave={context.wave}, Intent={context.market_intent}, Swings={len(results.get('swings', []))}")

        current_price = current_df['close'].iloc[-1]
        final_future = future_df['close'].iloc[-1]
        
        # [A] Finalize Current State Directional Bias
        bias = "NEUTRAL"
        if context.trend == "BULLISH":
             if context.wave == "IMPULSE": bias = "STRONG_BULL"
             elif context.wave == "CORRECTIVE": bias = "WEAK_BEAR"
        elif context.trend == "BEARISH":
             if context.wave == "IMPULSE": bias = "STRONG_BEAR"
             elif context.wave == "CORRECTIVE": bias = "WEAK_BULL"

        # Determine if prediction was successful
        success = False
        pnl_pct = 0
        
        # Metric 1: Directional Accuracy (Next Close)
        if "BULL" in bias:
             success = final_future > current_price
             pnl_pct = (final_future - current_price) / current_price * 100
        elif "BEAR" in bias:
             success = final_future < current_price
             pnl_pct = (current_price - final_future) / current_price * 100
        
        if bias != "NEUTRAL":
            predictions.append({
                'timestamp': current_df.index[-1],
                'bias': bias,
                'confidence': context.confidence,
                'pnl': pnl_pct,
                'success': success
            })
        
        # [B] Stability Logic
        swings = results.get('swings', [])
        if swings:
            last_swing = swings[-1]
            st_key = str(last_swing.timestamp)
            if st_key not in stability_tracker:
                stability_tracker[st_key] = []
            stability_tracker[st_key].append(context.market_intent)

    # 4. Analyze Results
    print("\n📦 GENERATING AUDIT REPORT...")
    
    # A. Prediction Accuracy
    pred_df = pd.DataFrame(predictions)
    total_acc = pred_df['success'].mean() * 100
    
    # High Confidence Accuracy (> 0.7)
    high_conf = pred_df[pred_df['confidence'] > 0.7]
    high_acc = high_conf['success'].mean() * 100 if not high_conf.empty else 0
    
    # B. Stability (Repaint Rate)
    repaint_count = 0
    total_swings_tracked = len(stability_tracker)
    for key, labels in stability_tracker.items():
        # If the label for the SAME swing changed more than once
        unique_labels = set(labels)
        if len(unique_labels) > 1:
            repaint_count += 1
            
    repaint_rate = (repaint_count / total_swings_tracked * 100) if total_swings_tracked > 0 else 0

    # 5. Output Summary
    print("-" * 50)
    print(f"✅ TOTAL ACCURACY (Direction): {total_acc:.2f}%")
    print(f"🔥 HIGH CONFIDENCE ACCURACY:  {high_acc:.2f}%")
    print(f"👻 REPAINT RATE:               {repaint_rate:.2f}%")
    print(f"💰 AVERAGE PNL PER INTENT:    {pred_df['pnl'].mean():.4f}%")
    print("-" * 50)
    
    # Verdict
    if total_acc > 60 and repaint_rate < 15:
        print("👑 VERDICT: SOVEREIGN V2 PASSED QUALITY GATE")
    else:
        print("⚠️ VERDICT: V2 REQUIRES FURTHER TUNING")

if __name__ == "__main__":
    audit_v2_engine()
