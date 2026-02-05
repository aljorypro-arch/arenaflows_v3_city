import time
import pandas as pd
import numpy as np
import sys
import os

# إضافة المسارات
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10 as EngineV10
from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector as EngineVector
from src.data.data_vault import DataVault

def run_speed_test():
    with open("speed_results_direct.txt", "w", encoding="utf-8") as f_out:
        f_out.write("🏁 STARTING SPEED TEST\n")
        try:
            vault = DataVault()
            df = vault.get_data("BTCUSDT", "5m").head(3000)
            f_out.write(f"📊 Testing on {len(df)} candles...\n")
            
            # 1. Test V10
            v10 = EngineV10()
            start = time.time()
            res10 = v10.calculate(df)
            t10 = time.time() - start
            f_out.write(f"🐢 V10 Standard Time: {t10:.4f}s\n")
            
            # 2. Test Vector
            vec = EngineVector()
            start = time.time()
            res_vec = vec.calculate(df)
            tvec = time.time() - start
            f_out.write(f"⚡ Vector Speed Time: {tvec:.4f}s\n")
            
            f_out.write(f"🚀 Speedup Factor: {t10/tvec:.2f}x\n")
            
            if len(res10) == len(res_vec):
                v10_swings = [(r['timestamp'], r['price_at_swing']) for r in res10 if r['swing_type'] == 'High Swing']
                vec_swings = [(r['timestamp'], r['price_at_swing']) for r in res_vec if r['swing_type'] == 'High Swing']
                
                f_out.write(f"V10 Swings (First 5): {v10_swings[:5]}\n")
                f_out.write(f"Vec Swings (First 5): {vec_swings[:5]}\n")

                if v10_swings == vec_swings:
                    f_out.write("✅ LOGIC MATCHES PERFECTLY.\n")
                else:
                    f_out.write("⚠️ LOGIC MISMATCH!\n")
            
            f_out.write("🏁 TEST COMPLETE\n")
        except Exception as e:
            f_out.write(f"❌ ERROR: {e}\n")

if __name__ == "__main__":
    run_speed_test()
