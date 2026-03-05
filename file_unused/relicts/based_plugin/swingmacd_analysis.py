# ==============================================================================
# 🔬 DEEP PERFORMANCE ANALYSIS: v10 vs Vector vs Sovereign
# ==============================================================================
import pandas as pd
import numpy as np
import time
from SwingMACD_v10 import SwingMACD_v10
from SwingMACD_Vector import SwingMACD_Vector
from SwingMACD_Sovereign import SwingMACD_Sovereign


def generate_test_data(num_candles: int = 1000) -> pd.DataFrame:
    """Generate realistic test data"""
    np.random.seed(42)
    
    base_price = 50000
    trend = np.linspace(0, 5000, num_candles)
    noise = np.random.randn(num_candles) * 500
    
    close = base_price + trend + noise
    high = close + np.abs(np.random.randn(num_candles) * 200)
    low = close - np.abs(np.random.randn(num_candles) * 200)
    volume = np.random.randint(100, 1000, num_candles)
    
    df = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=num_candles, freq='5min'),
        'time': pd.date_range('2024-01-01', periods=num_candles, freq='5min'),
        'close': close,
        'high': high,
        'low': low,
        'volume': volume
    })
    
    return df


def detailed_benchmark():
    """Detailed performance comparison"""
    print("=" * 100)
    print("🔬 DETAILED PERFORMANCE ANALYSIS")
    print("=" * 100)
    
    test_sizes = [500, 1000, 5000, 10000, 50000]
    
    print(f"\n{'Size':<10} {'v10 (s)':<12} {'Vector (s)':<12} {'Sovereign (s)':<15} {'v10 vs Vector':<15} {'v10 vs Sovereign':<15}")
    print("-" * 100)
    
    for size in test_sizes:
        df = generate_test_data(size)
        
        # Benchmark v10
        v10 = SwingMACD_v10()
        times_v10 = []
        for _ in range(3):  # Run 3 times for average
            start = time.time()
            results_v10 = v10.calculate(df)
            times_v10.append(time.time() - start)
        avg_v10 = np.mean(times_v10)
        
        # Benchmark Vector
        vector = SwingMACD_Vector()
        times_vector = []
        for _ in range(3):
            start = time.time()
            results_vector = vector.calculate(df)
            times_vector.append(time.time() - start)
        avg_vector = np.mean(times_vector)
        
        # Benchmark Sovereign
        sovereign = SwingMACD_Sovereign()
        times_sovereign = []
        for _ in range(3):
            start = time.time()
            results_sovereign = sovereign.calculate(df)
            times_sovereign.append(time.time() - start)
        avg_sovereign = np.mean(times_sovereign)
        
        speedup_vector = avg_v10 / avg_vector if avg_vector > 0 else 0
        speedup_sovereign = avg_v10 / avg_sovereign if avg_sovereign > 0 else 0
        
        print(f"{size:<10} {avg_v10:<12.4f} {avg_vector:<12.4f} {avg_sovereign:<15.4f} {speedup_vector:<15.1f}x {speedup_sovereign:<15.1f}x")
    
    print("\n" + "=" * 100)


def profiling_analysis():
    """Analyze where time is spent"""
    print("\n" + "=" * 100)
    print("⏱️ PROFILING ANALYSIS - Where is the time spent?")
    print("=" * 100)
    
    df = generate_test_data(10000)
    
    # Profile v10
    print("\n📊 v10 Breakdown:")
    v10 = SwingMACD_v10()
    
    start = time.time()
    close = df['close']
    ema_fast = close.ewm(span=12, adjust=False).mean()
    ema_slow = close.ewm(span=26, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    histogram = macd_line - signal_line
    time_macd = time.time() - start
    print(f"   MACD Calculation: {time_macd:.4f}s")
    
    start = time.time()
    results = []
    prev_hist = 0
    for i, row in df.iterrows():
        m = macd_line.iloc[i]
        h = histogram.iloc[i]
        s = signal_line.iloc[i]
        
        if pd.isna(m): m = 0
        if pd.isna(h): h = 0
        if pd.isna(s): s = 0
        
        color = "#2962FF"
        if h >= 0:
            color = "#26a69a" if h >= prev_hist else "#b2dfdb"
        else:
            color = "#ef5350" if h <= prev_hist else "#ffcdd2"
        
        prev_hist = h
        
        results.append({
            "timestamp": row.get('timestamp', row.get('time')),
            "macd": m,
            "signal": s,
            "histogram": h,
            "color": color,
            "high": row['high'],
            "low": row['low'],
            "close": row['close'],
            "volume": row['volume'],
            "swing_type": None,
            "price_at_swing": None,
            "hist_at_swing": None
        })
    time_loop = time.time() - start
    print(f"   Building Results (iterrows): {time_loop:.4f}s")
    print(f"   ⚠️ Loop takes {(time_loop / (time_macd + time_loop)) * 100:.1f}% of total time!")
    
    # Profile Sovereign
    print("\n📊 Sovereign Breakdown:")
    sovereign = SwingMACD_Sovereign()
    
    start = time.time()
    macd, signal, hist = sovereign._calculate_macd_vectorized(df['close'])
    time_macd_sov = time.time() - start
    print(f"   MACD Calculation: {time_macd_sov:.4f}s")
    
    start = time.time()
    colors = sovereign._apply_coloring_vectorized(hist)
    time_color = time.time() - start
    print(f"   Coloring (vectorized): {time_color:.4f}s")
    
    start = time.time()
    df_result = df.copy()
    df_result['macd'] = macd
    df_result['signal'] = signal
    df_result['histogram'] = hist
    df_result['color'] = colors
    df_result['swing_type'] = None
    df_result['price_at_swing'] = None
    df_result['hist_at_swing'] = None
    
    results_sov = []
    for idx, row in df_result.iterrows():
        results_sov.append({
            "timestamp": row.get('timestamp', row.get('time', idx)),
            "macd": row['macd'] if not pd.isna(row['macd']) else 0,
            "signal": row['signal'] if not pd.isna(row['signal']) else 0,
            "histogram": row['histogram'] if not pd.isna(row['histogram']) else 0,
            "color": row['color'],
            "high": row['high'],
            "low": row['low'],
            "close": row['close'],
            "volume": row['volume'],
            "swing_type": row['swing_type'],
            "price_at_swing": row['price_at_swing'],
            "hist_at_swing": row['hist_at_swing']
        })
    time_build = time.time() - start
    print(f"   Building Results (still uses loop): {time_build:.4f}s")
    print(f"   ⚠️ Building dict still takes {(time_build / (time_macd_sov + time_color + time_build)) * 100:.1f}% of time!")
    
    print("\n💡 INSIGHT:")
    print("   The bottleneck is NOT the MACD calculation (already vectorized in v10)")
    print("   The bottleneck is building the dict/list output format!")
    print("   To get 50x speedup, we need to eliminate the final dict-building loop.")
    
    print("\n" + "=" * 100)


def main():
    detailed_benchmark()
    profiling_analysis()


if __name__ == "__main__":
    main()
