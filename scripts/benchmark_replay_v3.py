
import pandas as pd
import numpy as np
import time
import os
import sys

# Add project root
sys.path.append(os.getcwd())

try:
    import replay_fast_core
    HAS_CYTHON = True
except ImportError:
    HAS_CYTHON = False
    print("⚠️ Cython core not found. Run: python setup_cython.py build_ext --inplace")

def benchmark():
    print("💎 SOVEREIGN BENCHMARK: REPLAY ENGINE SPEED TEST 💎")
    print("-" * 50)
    
    # 1. Create Mock Data (100,000 candles)
    n = 100000
    df = pd.DataFrame({
        'open': np.random.rand(n),
        'high': np.random.rand(n),
        'low': np.random.rand(n),
        'close': np.random.rand(n),
        'volume': np.random.rand(n)
    }, index=pd.date_range("2025-01-01", periods=n, freq="1min"))
    
    print(f"📊 Dataset Size: {n:,} candles")
    print("-" * 50)

    # TEST 1: iterrows() - The V2 Bottleneck
    start = time.time()
    for idx, row in df.iterrows():
        _ = row['close']
    v2_time = time.time() - start
    print(f"🐢 V2 (iterrows): {v2_time:.4f}s")

    # TEST 2: to_dict('records') - The V3 Python Turbo
    start = time.time()
    records = df.to_dict('records')
    for r in records:
        _ = r['close']
    v3_py_time = time.time() - start
    print(f"🚀 V3 (Vectorized Python): {v3_py_time:.4f}s  (Speedup: {v2_time/v3_py_time:.1f}x)")

    # TEST 3: Cython Core - The V3 Extreme
    if HAS_CYTHON:
        start = time.time()
        # Pre-convert to numpy as V3 does
        data_arr = df.values.astype(np.float64)
        records = replay_fast_core.process_candles_fast(data_arr)
        for r in records:
            _ = r['close']
        v3_cy_time = time.time() - start
        print(f"⚔️ V3 (Extreme Cython): {v3_cy_time:.4f}s  (Speedup vs V2: {v2_time/v3_cy_time:.1f}x)")
    
    print("-" * 50)
    print("👑 PROCLAMATION: The V3 Engine is ready for high-frequency war.")

if __name__ == "__main__":
    benchmark()
