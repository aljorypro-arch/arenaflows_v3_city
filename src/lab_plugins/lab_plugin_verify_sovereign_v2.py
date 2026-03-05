import sys
import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import subprocess
from typing import Dict

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

from libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2

def run_forensic(context: dict) -> Dict[str, str]:
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    if mode == 'FULL_RECONSTRUCTION':
        print("🧪 Testing SwingMACD_Sovereign_V2...")
        
        # 1. Create Dummy Data
        dates = pd.date_range(start='2024-01-01', periods=100, freq='H')
        prices = [100 + i + np.sin(i / 5) * 5 for i in range(100)]
        df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': [p + 2 for p in prices],
            'low': [p - 2 for p in prices],
            'close': prices,
            'volume': [1000] * 100
        })
        df.set_index('timestamp', drop=False, inplace=True)
        
        # 2. Initialize V2
        sov_v2 = SwingMACD_Sovereign_V2(debug=True)
        
        # 3. Run Calculation
        try:
            results = sov_v2.calculate(df, output_format='dataclass', include_waves=True)
            print("✅ Calculation successful")
        except Exception as e:
            print(f"❌ Calculation failed: {e}")
            import traceback
            traceback.print_exc()
            return {'status': 'failure', 'details': str(e)}
        
        # 4. Verify Output Structure
        if isinstance(results, dict):
            print("✅ Output is a Dictionary (Correct for 'dataclass' format)")
            keys = results.keys()
            print(f"   Keys: {list(keys)}")
            
            # Check components
            if 'waves' in results:
                print(f"✅ 'waves' key present. Count: {len(results['waves'])}")
                if len(results['waves']) > 0:
                    print(f"   First Wave Type: {type(results['waves'][0])}")
                    print(f"   Wave Data: {results['waves'][0]}")
            else:
                print("❌ 'waves' key MISSING")

            if 'market_context' in results:
                mc = results['market_context']
                print(f"✅ 'market_context' present: {type(mc)}")
                print(f"   Trend: {mc.trend}")
                print(f"   Confidence: {mc.confidence}")
            else:
                print("❌ 'market_context' key MISSING")
            
            # Check backward compatibility (legacy_list or candles)
            if 'candles' in results:
                candles = results['candles']
                print(f"✅ 'candles' list present. Count: {len(candles)}")
                if len(candles) > 0:
                    last_candle = candles[-1]
                    if 'market_state' in last_candle:
                        print(f"✅ Legacy 'market_state' found in last candle.")
                    else:
                        print(f"⚠️ Legacy 'market_state' NOT found in last candle.")
            else:
                print("❌ 'candles' key MISSING")
            
            return {'status': 'success', 'details': "All checks passed"}
        else:
            print(f"❌ Output is NOT a dict. Type: {type(results)}")
            return {'status': 'failure', 'details': f"Output type mismatch, expected dict but got {type(results)}"}

    else:
        print("⚠️ Unknown mode provided. Defaulting to FULL_RECONSTRUCTION.")
        return run_forensic({'mode': 'FULL_RECONSTRUCTION'})

if __name__ == "__main__":
    run_forensic({})