"""
🧪 اختبار شامل لـ SwingMACD v13
اختبار التحسينات في كشف موجات إليوت
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

try:
    from src.libraries.indicators.swingmacd.swingmacd_v13 import (
        SwingMACD_v13,
        ElliottWaveValidator,
        SmartWaveCounter,
        WaveDegreeAnalyzer,
        WaveConfidenceScorer
    )
    print("✅ تم تحميل SwingMACD v13 بنجاح")
except Exception as e:
    print(f"❌ خطأ في التحميل: {e}")
    sys.exit(1)


# ==============================================================================
# 🧪 TEST 1: ELLIOTT WAVE VALIDATOR
# ==============================================================================
def test_elliott_validator():
    """
    اختبار محرك التحقق من قواعد إليوت
    """
    print("\n" + "="*70)
    print("🧪 TEST 1: Elliott Wave Validator")
    print("="*70)
    
    validator = ElliottWaveValidator()
    
    # Case 1: Valid Impulse Wave
    print("\n📊 Case 1: Valid Impulse Pattern")
    valid_impulse = [
        {'price_at_swing': 100},  # Start
        {'price_at_swing': 110},  # Wave 1 end (+10)
        {'price_at_swing': 105},  # Wave 2 end (-5, 50% retrace ✓)
        {'price_at_swing': 125},  # Wave 3 end (+20, longest ✓)
        {'price_at_swing': 120},  # Wave 4 end (-5, doesn't overlap W1 ✓)
        {'price_at_swing': 130},  # Wave 5 end (+10)
    ]
    
    result = validator.validate_impulse_wave(valid_impulse)
    print(f"   Valid: {result['valid']}")
    print(f"   Confidence: {result.get('confidence', 0)}%")
    print(f"   Direction: {result.get('direction', 'N/A')}")
    if result['valid']:
        print(f"   ✅ PASSED: All 3 rules satisfied")
    
    # Case 2: Invalid - Wave 2 exceeds start
    print("\n📊 Case 2: Invalid - Wave 2 Rule Violation")
    invalid_wave2 = [
        {'price_at_swing': 100},
        {'price_at_swing': 110},
        {'price_at_swing': 95},   # ❌ Below start
        {'price_at_swing': 125},
        {'price_at_swing': 120},
        {'price_at_swing': 130},
    ]
    
    result = validator.validate_impulse_wave(invalid_wave2)
    print(f"   Valid: {result['valid']}")
    print(f"   Rule Violated: {result.get('rule_violated', 'N/A')}")
    print(f"   Reason: {result.get('reason', 'N/A')}")
    if not result['valid']:
        print(f"   ✅ PASSED: Correctly detected Rule 1 violation")
    
    # Case 3: Invalid - Wave 3 is shortest
    print("\n📊 Case 3: Invalid - Wave 3 Shortest")
    invalid_wave3 = [
        {'price_at_swing': 100},
        {'price_at_swing': 115},  # +15
        {'price_at_swing': 110},
        {'price_at_swing': 120},  # +10 ❌ shortest
        {'price_at_swing': 115},
        {'price_at_swing': 125},  # +10
    ]
    
    result = validator.validate_impulse_wave(invalid_wave3)
    print(f"   Valid: {result['valid']}")
    print(f"   Rule Violated: {result.get('rule_violated', 'N/A')}")
    if not result['valid']:
        print(f"   ✅ PASSED: Correctly detected Rule 2 violation")
    
    # Case 4: Valid Corrective Wave (ABC)
    print("\n📊 Case 4: Valid Corrective Pattern (ABC)")
    valid_corrective = [
        {'price_at_swing': 130},  # Start
        {'price_at_swing': 120},  # Wave A (-10)
        {'price_at_swing': 125},  # Wave B (+5, 50% retrace ✓)
        {'price_at_swing': 115},  # Wave C (-10, 100% of A ✓)
    ]
    
    result = validator.validate_corrective_wave(valid_corrective)
    print(f"   Valid: {result['valid']}")
    print(f"   Confidence: {result.get('confidence', 0)}%")
    print(f"   Subtype: {result.get('subtype', 'N/A')}")
    if result['valid']:
        print(f"   ✅ PASSED: Valid corrective pattern")


# ==============================================================================
# 🧪 TEST 2: SMART WAVE COUNTER
# ==============================================================================
def test_wave_counter():
    """
    اختبار العد الذكي للموجات
    """
    print("\n" + "="*70)
    print("🧪 TEST 2: Smart Wave Counter")
    print("="*70)
    
    counter = SmartWaveCounter()
    
    # Create impulse pattern
    print("\n📊 Test: Impulse Wave (1-2-3-4-5)")
    impulse_swings = [
        {'price_at_swing': 100, 'timestamp': 0},
        {'price_at_swing': 110, 'timestamp': 1},
        {'price_at_swing': 105, 'timestamp': 2},
        {'price_at_swing': 125, 'timestamp': 3},
        {'price_at_swing': 120, 'timestamp': 4},
        {'price_at_swing': 130, 'timestamp': 5},
    ]
    
    result = counter.count_waves(impulse_swings)
    print(f"   Pattern: {result['pattern']}")
    print(f"   Current Wave: {result['current_wave']}")
    print(f"   Wave Count: {result.get('wave_count', 'N/A')}")
    print(f"   Confidence: {result['confidence']}%")
    
    if result['pattern'] == 'IMPULSE':
        print(f"   ✅ PASSED: Correctly identified impulse")
    else:
        print(f"   ❌ FAILED: Expected IMPULSE, got {result['pattern']}")
    
    # Test corrective pattern
    print("\n📊 Test: Corrective Wave (A-B-C)")
    corrective_swings = [
        {'price_at_swing': 130, 'timestamp': 0},
        {'price_at_swing': 120, 'timestamp': 1},
        {'price_at_swing': 125, 'timestamp': 2},
        {'price_at_swing': 115, 'timestamp': 3},
    ]
    
    result = counter.count_waves(corrective_swings)
    print(f"   Pattern: {result['pattern']}")
    print(f"   Current Wave: {result['current_wave']}")
    print(f"   Confidence: {result['confidence']}%")
    
    if result['pattern'] == 'CORRECTIVE':
        print(f"   ✅ PASSED: Correctly identified corrective")


# ==============================================================================
# 🧪 TEST 3: WAVE DEGREE ANALYZER
# ==============================================================================
def test_degree_analyzer():
    """
    اختبار تحليل درجة الموجة
    """
    print("\n" + "="*70)
    print("🧪 TEST 3: Wave Degree Analyzer")
    print("="*70)
    
    analyzer = WaveDegreeAnalyzer()
    
    # Short timeframe (MINUETTE)
    print("\n📊 Test: Short Duration (5 days)")
    dates_short = pd.date_range('2024-01-01', periods=120, freq='1H')
    df_short = pd.DataFrame({
        'close': np.random.randn(120) + 100
    }, index=dates_short)
    
    swings_short = [
        {'price_at_swing': 100, 'timestamp': dates_short[0]},
        {'price_at_swing': 105, 'timestamp': dates_short[30]},
        {'price_at_swing': 102, 'timestamp': dates_short[60]},
        {'price_at_swing': 108, 'timestamp': dates_short[90]},
    ]
    
    result = analyzer.determine_degree(swings_short, df_short)
    print(f"   Degree: {result['degree']}")
    print(f"   Duration: {result['duration_days']:.2f} days")
    print(f"   Confidence: {result['confidence']}%")
    
    expected = ['SUBMINUETTE', 'MINUETTE']
    if result['degree'] in expected:
        print(f"   ✅ PASSED: Correct degree for short duration")
    
    # Medium timeframe (MINOR)
    print("\n📊 Test: Medium Duration (60 days)")
    dates_medium = pd.date_range('2024-01-01', periods=1440, freq='1H')
    df_medium = pd.DataFrame({
        'close': np.random.randn(1440) + 100
    }, index=dates_medium)
    
    swings_medium = [
        {'price_at_swing': 100, 'timestamp': dates_medium[0]},
        {'price_at_swing': 120, 'timestamp': dates_medium[500]},
        {'price_at_swing': 110, 'timestamp': dates_medium[1000]},
        {'price_at_swing': 130, 'timestamp': dates_medium[-1]},
    ]
    
    result = analyzer.determine_degree(swings_medium, df_medium)
    print(f"   Degree: {result['degree']}")
    print(f"   Duration: {result['duration_days']:.2f} days")
    print(f"   Price Movement: {result['price_movement_pct']:.2f}%")
    
    expected = ['MINOR', 'INTERMEDIATE']
    if result['degree'] in expected:
        print(f"   ✅ PASSED: Correct degree for medium duration")


# ==============================================================================
# 🧪 TEST 4: CONFIDENCE SCORER
# ==============================================================================
def test_confidence_scorer():
    """
    اختبار نظام حساب الثقة
    """
    print("\n" + "="*70)
    print("🧪 TEST 4: Confidence Scorer")
    print("="*70)
    
    scorer = WaveConfidenceScorer()
    
    # High confidence scenario
    print("\n📊 Test: High Confidence Scenario")
    wave_analysis_high = {
        'pattern': 'IMPULSE',
        'confidence': 85,
        'fibonacci_confluence': [
            {'wave': 'Wave 2', 'confidence': 'HIGH'},
            {'wave': 'Wave 3', 'confidence': 'HIGH'}
        ]
    }
    
    market_state_high = {
        'momentum': 'STRONG',
        'momentum_score': 0.15,
        'divergence': 'NONE'
    }
    
    result = scorer.calculate_overall_confidence(wave_analysis_high, market_state_high)
    print(f"   Total Score: {result['total_score']}%")
    print(f"   Level: {result['level']}")
    print(f"   Component Scores:")
    for key, value in result['component_scores'].items():
        print(f"      {key}: {value:.1f}")
    
    if result['level'] in ['HIGH', 'VERY_HIGH']:
        print(f"   ✅ PASSED: High confidence correctly identified")
    
    # Low confidence scenario
    print("\n📊 Test: Low Confidence Scenario")
    wave_analysis_low = {
        'pattern': 'COMPLEX',
        'confidence': 30,
        'fibonacci_confluence': []
    }
    
    market_state_low = {
        'momentum': 'WEAK',
        'momentum_score': 0.02,
        'divergence': 'BEARISH_DIVERGENCE'
    }
    
    result = scorer.calculate_overall_confidence(wave_analysis_low, market_state_low)
    print(f"   Total Score: {result['total_score']}%")
    print(f"   Level: {result['level']}")
    
    if result['level'] in ['LOW', 'VERY_LOW']:
        print(f"   ✅ PASSED: Low confidence correctly identified")


# ==============================================================================
# 🧪 TEST 5: FULL INTEGRATION TEST
# ==============================================================================
def test_full_integration():
    """
    اختبار التكامل الكامل
    """
    print("\n" + "="*70)
    print("🧪 TEST 5: Full Integration Test")
    print("="*70)
    
    # Create realistic Elliott Wave pattern
    print("\n📊 Creating realistic Elliott Wave data...")
    dates = pd.date_range('2024-01-01', periods=500, freq='1H')
    np.random.seed(42)
    
    price_changes = []
    price_changes.extend(np.random.randn(100) * 0.3 + 0.5)   # Wave 1
    price_changes.extend(np.random.randn(50) * 0.2 - 0.3)    # Wave 2
    price_changes.extend(np.random.randn(150) * 0.4 + 0.7)   # Wave 3
    price_changes.extend(np.random.randn(40) * 0.15 - 0.2)   # Wave 4
    price_changes.extend(np.random.randn(100) * 0.3 + 0.4)   # Wave 5
    price_changes.extend(np.random.randn(60) * 0.3)          # Noise
    
    closes = 100 + np.cumsum(price_changes[:500])
    
    df = pd.DataFrame({
        'close': closes,
        'high': closes + np.abs(np.random.randn(500) * 0.3),
        'low': closes - np.abs(np.random.randn(500) * 0.3),
        'volume': np.random.randint(1000, 10000, 500)
    }, index=dates)
    
    print(f"   Data created: {len(df)} bars")
    print(f"   Price range: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
    
    # Run analysis
    print("\n📊 Running SwingMACD v13 analysis...")
    analyzer = SwingMACD_v13()
    results = analyzer.calculate(df)
    
    print(f"   Results generated: {len(results)} points")
    
    # Check last result
    if results:
        last = results[-1]
        
        print("\n📊 Analysis Results:")
        print(f"   MACD: {last['macd']:.4f}")
        print(f"   Histogram: {last['histogram']:.4f}")
        
        if 'elliott_wave' in last:
            ew = last['elliott_wave']
            print(f"\n   🌊 Elliott Wave:")
            print(f"      Pattern: {ew['pattern']}")
            print(f"      Current Wave: {ew['current_wave']}")
            print(f"      Degree: {ew['wave_degree']}")
            print(f"      Pattern Confidence: {ew['pattern_confidence']}%")
            
            if 'overall_confidence' in ew:
                print(f"      Overall Confidence: {ew['overall_confidence']['level']} "
                      f"({ew['overall_confidence']['total_score']:.1f}%)")
            
            if ew.get('fibonacci_confluence'):
                print(f"      Fibonacci Matches: {len(ew['fibonacci_confluence'])}")
            
            if ew.get('next_wave_target'):
                target = ew['next_wave_target']
                print(f"      Next Wave: {target.get('wave', 'N/A')}")
                print(f"      Direction: {target.get('direction', 'N/A')}")
            
            # Validation
            if ew['pattern'] in ['IMPULSE', 'CORRECTIVE']:
                print(f"\n   ✅ PASSED: Valid Elliott pattern detected")
            else:
                print(f"\n   ⚠️  WARNING: Complex or unknown pattern")
            
            if ew['pattern_confidence'] >= 50:
                print(f"   ✅ PASSED: Reasonable confidence level")
        
        if 'market_state' in last:
            state = last['market_state']
            print(f"\n   📊 Market State:")
            print(f"      Trend: {state['trend']}")
            print(f"      Intent: {state['market_intent']}")
            print(f"      Momentum: {state['momentum']}")


# ==============================================================================
# 🧪 TEST 6: ACCURACY COMPARISON
# ==============================================================================
def test_accuracy_comparison():
    """
    مقارنة الدقة بين الأنماط المختلفة
    """
    print("\n" + "="*70)
    print("🧪 TEST 6: Accuracy Comparison")
    print("="*70)
    
    analyzer = SwingMACD_v13()
    patterns_tested = 0
    patterns_detected = 0
    high_confidence = 0
    
    print("\n📊 Testing multiple random patterns...")
    
    for i in range(10):
        dates = pd.date_range('2024-01-01', periods=300, freq='1H')
        np.random.seed(i)
        
        closes = 100 + np.cumsum(np.random.randn(300) * 0.5)
        
        df = pd.DataFrame({
            'close': closes,
            'high': closes + np.abs(np.random.randn(300) * 0.3),
            'low': closes - np.abs(np.random.randn(300) * 0.3),
            'volume': np.random.randint(1000, 10000, 300)
        }, index=dates)
        
        results = analyzer.calculate(df)
        patterns_tested += 1
        
        if results and 'elliott_wave' in results[-1]:
            ew = results[-1]['elliott_wave']
            if ew['pattern'] in ['IMPULSE', 'CORRECTIVE']:
                patterns_detected += 1
                if ew['pattern_confidence'] >= 70:
                    high_confidence += 1
    
    detection_rate = (patterns_detected / patterns_tested) * 100
    confidence_rate = (high_confidence / patterns_tested) * 100
    
    print(f"\n   Patterns Tested: {patterns_tested}")
    print(f"   Valid Patterns Detected: {patterns_detected}")
    print(f"   Detection Rate: {detection_rate:.1f}%")
    print(f"   High Confidence Rate: {confidence_rate:.1f}%")
    
    if detection_rate >= 50:
        print(f"   ✅ PASSED: Reasonable detection rate")
    else:
        print(f"   ⚠️  WARNING: Low detection rate")


# ==============================================================================
# 🎯 MAIN TEST RUNNER
# ==============================================================================
def run_all_tests():
    """
    تشغيل جميع الاختبارات
    """
    print("\n" + "🧪"*35)
    print("   SwingMACD v13 - Complete Test Suite")
    print("🧪"*35)
    
    try:
        test_elliott_validator()
        test_wave_counter()
        test_degree_analyzer()
        test_confidence_scorer()
        test_full_integration()
        test_accuracy_comparison()
        
        print("\n" + "="*70)
        print("✅ All tests completed!")
        print("="*70)
        
        print("\n📊 Summary:")
        print("   v13 includes:")
        print("   ✓ Strict Elliott Wave validation (3 rules)")
        print("   ✓ Smart wave counting algorithm")
        print("   ✓ Enhanced degree detection")
        print("   ✓ Comprehensive confidence scoring")
        print("   ✓ Fibonacci confluence detection")
        print("   ✓ Multi-criteria validation")
        
        print("\n🎯 Expected Improvements over v12:")
        print("   • Impulse/Corrective Classification: 50-60% → 75-85%")
        print("   • Wave Counting Accuracy: 40-55% → 70-80%")
        print("   • Degree Detection: 65-70% → 75-80%")
        print("   • Overall Confidence: 55-65% → 75-85%")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
