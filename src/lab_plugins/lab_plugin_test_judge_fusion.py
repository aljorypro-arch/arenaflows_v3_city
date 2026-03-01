import sys
import os
from datetime import datetime, timedelta
import logging
import pandas as pd
import numpy as np
import subprocess
from typing import Dict

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("JudgeTestReal")

# Add Project Root to Path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

try:
    from src.tools.forge.battleV3.Judge_Sovereign_Fusion import Judge_Sovereign_Fusion
except ImportError:
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/tools/forge/battleV3')))
    from Judge_Sovereign_Fusion import Judge_Sovereign_Fusion

def load_real_data(filepath: str, limit: int = 500) -> pd.DataFrame:
    """Load real data from Parquet."""
    if not os.path.exists(filepath):
        logger.error(f"❌ File not found: {filepath}")
        return None
    
    try:
        df = pd.read_parquet(filepath)
        # Rename columns to standard lowercase
        df.columns = [c.lower() for c in df.columns]

        # Reset index if it's named 'timestamp' to avoid ambiguity
        if df.index.name == 'timestamp':
            df = df.reset_index()
        
        # Ensure timestamp column exists
        if 'timestamp' not in df.columns:
            if isinstance(df.index, pd.DatetimeIndex):
                df['timestamp'] = df.index
            elif 'open_time' in df.columns:
                df['timestamp'] = pd.to_datetime(df['open_time'], unit='ms')
            else:
                # Fallback: Generate dummy timestamps if missing
                logger.warning("⚠️ No timestamp found. Generating dummy timestamps.")
                df['timestamp'] = [datetime.now() - timedelta(minutes=15 * i) for i in range(len(df))][::-1]
        
        # Sort and take last N candles
        df = df.sort_values('timestamp')
        return df.tail(limit)
    except Exception as e:
        logger.error(f"❌ Error loading parquet: {e}")
        return None

def run_forensic(context: Dict) -> Dict:
    """Run the Judge Fusion Test with Real Data & Verify Outcome."""
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    if mode == 'FULL_RECONSTRUCTION':
        logger.info("⚖️ Starting Judge Fusion Backtest (REAL DATA BTCUSDT)...")
        
        # 1. Load Data
        full_df = load_real_data(PARQUET_PATH, limit=1000)
        if full_df is None or full_df.empty:
            logger.error("❌ No data loaded. Aborting.")
            return {'status': 'ABORTED', 'message': 'No data available'}
        
        logger.info(f"📊 Loaded {len(full_df)} candles for Backtest.")
        
        # 2. Initialize Judge
        judge = Judge_Sovereign_Fusion()
        
        # 3. Scan for Signal (Simulate iterating through time)
        start_idx = 200
        end_idx = len(full_df) - 50  # Leave room for outcome
        
        trade_signal = None
        entry_candle = None
        entry_index = 0
        
        logger.info("🔍 Scanning for STRONG signals...")
        
        for i in range(start_idx, end_idx):
            # Slice data up to "current" moment i
            current_view = full_df.iloc[i-200:i+1].copy()  # 200 candle lookback
            
            try:
                verdict = judge.get_verdict(current_view)
                signal = verdict.get('signal')
                
                if signal in ["BUY", "SELL"]:
                    trade_signal = verdict
                    entry_candle = current_view.iloc[-1]
                    entry_index = i
                    logger.info(f"🚀 Signal Found at {entry_candle['timestamp']}: {signal} | Conf: {verdict['confidence']:.1f}%")
                    logger.info(f"   Price: {entry_candle['close']} | TP: {verdict['take_profit']:.2f} | SL: {verdict['stop_loss']:.2f}")
                    logger.info(f"   Reason: {verdict['reason']}")
                    break  # Stop at first signal to test it
                    
            except Exception as e:
                continue

        if not trade_signal:
            logger.warning("⚠️ No STRONG signals found in the scanned period.")
            return {'status': 'NO_SIGNALS', 'message': 'No strong signals detected'}

        # 4. Verify Outcome (Walk forward)
        logger.info("⏳ Verifying Trade Outcome...")
        outcome = "PENDING"
        pnl = 0.0
        exit_price = 0.0
        exit_time = None
        
        tp = trade_signal['take_profit']
        sl = trade_signal['stop_loss']
        is_buy = trade_signal['signal'] == "BUY"
        entry_price = entry_candle['close']
        
        for j in range(entry_index + 1, len(full_df)):
            future_candle = full_df.iloc[j]
            high = future_candle['high']
            low = future_candle['low']
            
            if is_buy:
                if high >= tp:
                    outcome = "WIN (TP HIT)"
                    exit_price = tp
                    exit_time = future_candle['timestamp']
                    break
                if low <= sl:
                    outcome = "LOSS (SL HIT)"
                    exit_price = sl
                    exit_time = future_candle['timestamp']
                    break
            else:  # SELL
                if low <= tp:
                    outcome = "WIN (TP HIT)"
                    exit_price = tp
                    exit_time = future_candle['timestamp']
                    break
                if high >= sl:
                    outcome = "LOSS (SL HIT)"
                    exit_price = sl
                    exit_time = future_candle['timestamp']
                    break
        
        # 5. Report
        logger.info("="*40)
        logger.info(f"🏁 TRADE RESULT: {outcome}")
        logger.info("="*40)
        
        if exit_time:
            if is_buy:
                pnl_percent = ((exit_price - entry_price) / entry_price) * 100
            else:
                pnl_percent = ((entry_price - exit_price) / entry_price) * 100
            
            logger.info(f"Entry: {entry_candle['timestamp']} @ {entry_price:.2f}")
            logger.info(f"Exit:  {exit_time} @ {exit_price:.2f}")
            logger.info(f"PnL:   {pnl_percent:.2f}%")
            logger.info(f"Duration: {j - entry_index} candles")
        else:
            logger.info("Trade still open at end of data.")
            current_price = full_df.iloc[-1]['close']
            if is_buy:
                floating_pnl = ((current_price - entry_price) / entry_price) * 100
            else:
                floating_pnl = ((entry_price - current_price) / entry_price) * 100
            logger.info(f"Floating PnL: {floating_pnl:.2f}%")

        logger.info("="*40)
        
        return {'status': 'COMPLETED', 'message': outcome, 'pnl_percent': pnl_percent}
    else:
        logger.warning("⚠️ Unknown mode provided. Defaulting to FULL_RECONSTRUCTION.")
        return run_forensic({'mode': 'FULL_RECONSTRUCTION'})

if __name__ == "__main__":
    test_context = {'mode': 'FULL_RECONSTRUCTION'}
    result = run_forensic(test_context)
    print(result)