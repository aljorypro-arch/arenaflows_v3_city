# ==============================================================================
# 🧪 SOVEREIGN TEST LAB: SwingMACD_Sovereign Verification
# ------------------------------------------------------------------------------
# PURPOSE: Verify accuracy, performance, and new features
# ==============================================================================
import pandas as pd
import numpy as np
import time
from SwingMACD_v10 import SwingMACD_v10
from SwingMACD_Sovereign import SwingMACD_Sovereign

def generate_test_data(num_candles: int = 1000) -> pd.DataFrame:
    """Generate realistic test data"""
    np.random.seed(42)
    
    # Generate price data with trend
    base_price = 50000
    trend = np.linspace(0, 5000, num_candles)
    noise = np.random.randn(num_candles) * 500
    
    close = base_price + trend + noise
    high = close + np.abs(np.random.randn(num_candles) * 200)
    low = close - np.abs(np.random.randn(num_candles) * 200)
    volume = np.random.randint(100, 1000, num_candles)
    
    df = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=num_candles, freq='5min'),
        'close': close,
        'high': high,
        'low': low,
        'volume': volume
    })
    
    return df


def test_accuracy():
    """Test 1: Verify results match v10 exactly"""
    print("=" * 80)
    print("🎯 TEST 1: ACCURACY VERIFICATION (vs v10)")
    print("=" * 80)
    
    df = generate_test_data(500)
    
    # Calculate with v10
    v10 = SwingMACD_v10()
    results_v10 = v10.calculate(df)
    
    # Calculate with Sovereign
    sovereign = SwingMACD_Sovereign()
    results_sovereign = sovereign.calculate(df)
    
    # Compare key metrics
    print(f"\n📊 Results Count:")
    print(f"   v10:       {len(results_v10)}")
    print(f"   Sovereign: {len(results_sovereign)}")
    
    # Compare last 5 candles
    print(f"\n📊 Last 5 Candles Comparison:")
    for i in range(-5, 0):
        v10_item = results_v10[i]
        sov_item = results_sovereign[i]
        
        macd_match = abs(v10_item['macd'] - sov_item['macd']) < 0.0001
        hist_match = abs(v10_item['histogram'] - sov_item['histogram']) < 0.0001
        color_match = v10_item['color'] == sov_item['color']
        swing_match = v10_item['swing_type'] == sov_item['swing_type']
        
        status = "✅" if all([macd_match, hist_match, color_match, swing_match]) else "❌"
        print(f"   Candle {i}: {status}")
        
        if not all([macd_match, hist_match, color_match, swing_match]):
            print(f"      v10 MACD: {v10_item['macd']:.4f}, Sovereign: {sov_item['macd']:.4f}")
            print(f"      v10 Hist: {v10_item['histogram']:.4f}, Sovereign: {sov_item['histogram']:.4f}")
            print(f"      v10 Color: {v10_item['color']}, Sovereign: {sov_item['color']}")
            print(f"      v10 Swing: {v10_item['swing_type']}, Sovereign: {sov_item['swing_type']}")
    
    # Count swings
    v10_swings = sum(1 for r in results_v10 if r['swing_type'])
    sov_swings = sum(1 for r in results_sovereign if r['swing_type'])
    
    print(f"\n📊 Swing Detection:")
    print(f"   v10:       {v10_swings} swings")
    print(f"   Sovereign: {sov_swings} swings")
    print(f"   Match: {'✅' if v10_swings == sov_swings else '❌'}")
    
    print("\n" + "=" * 80)


def test_performance():
    """Test 2: Benchmark performance"""
    print("=" * 80)
    print("⚡ TEST 2: PERFORMANCE BENCHMARK")
    print("=" * 80)
    
    test_sizes = [1000, 5000, 10000]
    
    for size in test_sizes:
        df = generate_test_data(size)
        
        # Benchmark v10
        v10 = SwingMACD_v10()
        start = time.time()
        results_v10 = v10.calculate(df)
        time_v10 = time.time() - start
        
        # Benchmark Sovereign
        sovereign = SwingMACD_Sovereign()
        start = time.time()
        results_sovereign = sovereign.calculate(df)
        time_sovereign = time.time() - start
        
        speedup = time_v10 / time_sovereign if time_sovereign > 0 else 0
        
        print(f"\n📊 {size} Candles:")
        print(f"   v10:       {time_v10:.4f}s")
        print(f"   Sovereign: {time_sovereign:.4f}s")
        print(f"   Speedup:   {speedup:.1f}x {'⚡' if speedup > 10 else ''}")
    
    print("\n" + "=" * 80)


def test_new_features():
    """Test 3: Verify new features (waves, divergence, confidence)"""
    print("=" * 80)
    print("🧠 TEST 3: NEW FEATURES VERIFICATION")
    print("=" * 80)
    
    df = generate_test_data(500)
    sovereign = SwingMACD_Sovereign()
    
    # Test 1: Basic mode (dict)
    print("\n📊 Test 3.1: Basic Mode (dict)")
    results_basic = sovereign.calculate(df)
    print(f"   Output type: {type(results_basic)}")
    print(f"   Results count: {len(results_basic)}")
    print(f"   Has market_state: {'market_state' in results_basic[-1]}")
    
    if 'market_state' in results_basic[-1]:
        ms = results_basic[-1]['market_state']
        print(f"   Trend: {ms['trend']}")
        print(f"   Wave: {ms['wave']}")
        print(f"   Confidence: {ms['confidence']:.2f}")
        print(f"   Reliability: {ms['reliability']}")
    
    # Test 2: Advanced mode with waves
    print("\n📊 Test 3.2: Advanced Mode (with waves)")
    results_waves = sovereign.calculate(df, output_format='dataclass', include_waves=True)
    print(f"   Output type: {type(results_waves)}")
    print(f"   Has waves: {results_waves['waves'] is not None}")
    
    if results_waves['waves']:
        waves = results_waves['waves']
        print(f"   Wave count: {len(waves)}")
        print(f"   Last wave type: {waves[-1].wave_type}")
        print(f"   Last wave duration: {waves[-1].duration()} candles")
        
        # Check for traps
        traps = [w for w in waves if w.is_trap_candidate]
        print(f"   Trap candidates: {len(traps)}")
        if traps:
            print(f"   First trap score: {traps[0].trap_score:.2f}")
            print(f"   First trap retracement: {traps[0].retracement_ratio:.2%}")
    
    # Test 3: Advanced mode with divergence
    print("\n📊 Test 3.3: Advanced Mode (with divergence)")
    results_div = sovereign.calculate(df, output_format='dataclass', include_divergence=True)
    print(f"   Has divergences: {results_div['divergences'] is not None}")
    
    if results_div['divergences']:
        divs = results_div['divergences']
        print(f"   Divergence count: {len(divs)}")
        if divs:
            print(f"   First divergence type: {divs[0].divergence_type}")
            print(f"   First divergence confidence: {divs[0].confidence:.2f}")
            print(f"   Description: {divs[0].description}")
    
    # Test 4: Full mode (all features)
    print("\n📊 Test 3.4: Full Mode (all features)")
    results_full = sovereign.calculate(
        df, 
        output_format='dataclass', 
        include_waves=True, 
        include_divergence=True
    )
    print(f"   Has candles: {len(results_full['candles'])}")
    print(f"   Has waves: {results_full['waves'] is not None}")
    print(f"   Has divergences: {results_full['divergences'] is not None}")
    print(f"   Has market_context: {results_full['market_context'] is not None}")
    
    print("\n" + "=" * 80)


def test_data_validation():
    """Test 4: Data validation"""
    print("=" * 80)
    print("🔍 TEST 4: DATA VALIDATION")
    print("=" * 80)
    
    sovereign = SwingMACD_Sovereign()
    
    # Test 1: Empty DataFrame
    print("\n📊 Test 4.1: Empty DataFrame")
    try:
        sovereign.calculate(pd.DataFrame())
        print("   ❌ Should have raised ValueError")
    except ValueError as e:
        print(f"   ✅ Correctly rejected: {e}")
    
    # Test 2: Missing columns
    print("\n📊 Test 4.2: Missing Columns")
    df_bad = pd.DataFrame({'close': [1, 2, 3]})
    try:
        sovereign.calculate(df_bad)
        print("   ❌ Should have raised ValueError")
    except ValueError as e:
        print(f"   ✅ Correctly rejected: {e}")
    
    # Test 3: Insufficient data
    print("\n📊 Test 4.3: Insufficient Data")
    df_small = generate_test_data(30)
    try:
        sovereign.calculate(df_small)
        print("   ❌ Should have raised ValueError")
    except ValueError as e:
        print(f"   ✅ Correctly rejected: {e}")
    
    # Test 4: NaN values
    print("\n📊 Test 4.4: NaN Values")
    df_nan = generate_test_data(100)
    df_nan.loc[50, 'close'] = np.nan
    try:
        sovereign.calculate(df_nan)
        print("   ❌ Should have raised ValueError")
    except ValueError as e:
        print(f"   ✅ Correctly rejected: {e}")
    
    print("\n" + "=" * 80)


def main():
    """Run all tests"""
    print("\n")
    print("👑" * 40)
    print("   SWINGMACD SOVEREIGN - VERIFICATION SUITE")
    print("👑" * 40)
    print("\n")
    
    # Run tests
    test_accuracy()
    print("\n")
    
    test_performance()
    print("\n")
    
    test_new_features()
    print("\n")
    
    test_data_validation()
    print("\n")
    
    print("=" * 80)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 80)
    print("\n")


if __name__ == "__main__":
    main()
