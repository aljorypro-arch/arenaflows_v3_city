
import sys
import os
import pandas as pd
import numpy as np
import json
from datetime import datetime

# ------------------------------------------------------------------------------
# 🔧 SETUP PATHS
# ------------------------------------------------------------------------------
# Add project root to sys.path to allow imports from src
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

print(f"Project Root: {project_root}")

# ------------------------------------------------------------------------------
# 📥 IMPORT INDICATORS
# ------------------------------------------------------------------------------
try:
    from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
    from src.libraries.indicators.swingmacd.swingmacd_v11 import SwingMACD_v11
    from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign # v12 equivalent
    from src.libraries.indicators.swingmacd.swingmacd_v13 import SwingMACD_v13
    print("✅ All indicators imported successfully.")
except ImportError as e:
    print(f"❌ Error importing indicators: {e}")
    sys.exit(1)

# ------------------------------------------------------------------------------
# 💾 DATA LOADING
# ------------------------------------------------------------------------------
DATA_DIR = os.path.join(project_root, 'data', 'parquet_db')
TIMEFRAMES = ['1m', '5m', '15m']
SYMBOL = 'BTCUSDT'

def load_data(tf):
    file_path = os.path.join(DATA_DIR, f"{SYMBOL}_{tf}.parquet")
    if not os.path.exists(file_path):
        print(f"⚠️ Data file not found: {file_path}")
        return None
    
    try:
        df = pd.read_parquet(file_path)
        # Ensure standard columns (lower case)
        df.columns = [c.lower() for c in df.columns]
        # Sort by index (time) just in case
        df = df.sort_index()
        # Take last 1000 candles for performance/clarity in chart
        return df.tail(1000)
    except Exception as e:
        print(f"❌ Error loading {file_path}: {e}")
        return None

# ------------------------------------------------------------------------------
# ⚙️ INDICATOR EXECUTION
# ------------------------------------------------------------------------------
def run_indicators(df):
    results = {}
    
    # --- v10 ---
    print("   👉 Running v10...")
    ind_v10 = SwingMACD_v10()
    res_v10 = ind_v10.calculate(df)
    results['v10'] = process_results(res_v10, 'v10')
    
    # --- v11 ---
    print("   👉 Running v11...")
    ind_v11 = SwingMACD_v11()
    res_v11 = ind_v11.calculate(df)
    results['v11'] = process_results(res_v11, 'v11')
    
    # --- v12 (Sovereign) ---
    print("   👉 Running v12 (Sovereign)...")
    ind_sov = SwingMACD_Sovereign()
    # Sovereign returns dict with 'candles', 'market_context' etc if formatted, 
    # but default calculate returns list of dicts similar to v10/v11
    res_sov = ind_sov.calculate(df, output_format='dict') 
    results['v12'] = process_results(res_sov, 'v12')
    
    # --- v13 ---
    print("   👉 Running v13...")
    ind_v13 = SwingMACD_v13()
    res_v13 = ind_v13.calculate(df)
    results['v13'] = process_results(res_v13, 'v13')
    
    return results

def process_results(data, version):
    """
    Extract only necessary fields for visualization to keep file size down.
    Convert timestamps to milliseconds.
    """
    processed = []
    zigzag_points = []
    
    for row in data:
        # Handle timestamp (pandas Timestamp to millis)
        ts = row['timestamp']
        if isinstance(ts, (pd.Timestamp, datetime)):
            ts_ms = int(ts.timestamp() * 1000)
        else:
            ts_ms = ts # Assume already int or str (needs handling if str)
            
        item = {
            'timestamp': ts_ms,
            'open': row.get('open', 0), # Might not be in indicator output, usually need raw df
            'high': row.get('high', 0),
            'low': row.get('low', 0),
            'close': row.get('close', 0),
            'volume': row.get('volume', 0),
            'macd': row.get('macd', 0),
            'signal': row.get('signal', 0),
            'histogram': row.get('histogram', 0),
            'color': row.get('color', '#000000'),
            'swing_type': row.get('swing_type'),
            'price_at_swing': row.get('price_at_swing'),
            'market_state': row.get('market_state')
        }
        
        # Extract Zigzag points (Swings)
        if item['swing_type']:
            zigzag_points.append({
                'timestamp': ts_ms,
                'price': item['price_at_swing'],
                'type': item['swing_type']
            })
            
        processed.append(item)
        
    return {
        'candles': processed,
        'zigzag': zigzag_points
    }

# ------------------------------------------------------------------------------
# 🚀 MAIN LOOP
# ------------------------------------------------------------------------------
final_data = {}

for tf in TIMEFRAMES:
    print(f"\nProcessing {tf} timeframe...")
    df = load_data(tf)
    if df is not None:
        # Note: Indicator output usually contains MACD info + OHLC if indicator preserves it.
        # SwingMACD implementations usually append cols or return list of dicts with OHLC.
        # Let's verify if we need to merge with original DF. 
        # Looking at code: v10 appends "high", "low", "close" to results. 
        # So we should be good.
        
        frame_results = run_indicators(df)
        final_data[tf] = frame_results

# ------------------------------------------------------------------------------
# 📤 EXPORT
# ------------------------------------------------------------------------------
output_file = os.path.join(current_dir, 'data.js')
print(f"\nSaving data to {output_file}...")

# Wrap in JS variable
js_content = f"const SWING_MACD_DATA = {json.dumps(final_data, indent=2)};"

with open(output_file, 'w', encoding='utf-8') as f:
    f.write(js_content)

print("✅ Data generation complete!")
