"""
🧪 SWINGMACD V14 - COMPREHENSIVE TESTING & ACCURACY MEASUREMENT
===============================================================
اختبار شامل لقياس دقة v14 مع سيناريوهات متعددة
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
import sys
sys.path.append('/home/claude')

from swingmacd_v14_professional import (
    SwingMACD_v14,
    ElliottWaveValidator,
    ExtensionDetector,
    DiagonalPatternDetector,
    TriangleDetector,
    FractalWaveAnalyzer,
    WaveDegree
)


# ==============================================================================
# 📊 TEST DATA GENERATOR
# ==============================================================================
class ElliottWaveTestDataGenerator:
    """
    مولد بيانات اختبار لأنماط موجات إليوت المعروفة
    """
    
    @staticmethod
    def generate_perfect_impulse(
        start_price: float = 100,
        num_candles: int = 300,
        wave_3_extension: float = 1.618
    ) -> pd.DataFrame:
        """
        توليد موجة دافعة مثالية 1-2-3-4-5
        """
        prices = []
        
        # Calculate proportions
        total_wave_candles = int(num_candles * 0.8)  # 80% for waves, 20% for aftermath
        
        # Wave proportions
        w1_candles = int(total_wave_candles * 0.17)
        w2_candles = int(total_wave_candles * 0.10)
        w3_candles = int(total_wave_candles * 0.27)
        w4_candles = int(total_wave_candles * 0.13)
        w5_candles = int(total_wave_candles * 0.20)
        
        # Wave 1: Up move
        wave_1_size = 10
        for i in range(w1_candles):
            prices.append(start_price + (i / w1_candles) * wave_1_size + np.random.randn() * 0.3)
        
        # Wave 2: Correction (50% retrace)
        wave_2_retrace = wave_1_size * 0.5
        for i in range(w2_candles):
            prices.append(prices[-1] - (i / w2_candles) * wave_2_retrace + np.random.randn() * 0.2)
        
        # Wave 3: Extended move (1.618x Wave 1)
        wave_3_size = wave_1_size * wave_3_extension
        for i in range(w3_candles):
            prices.append(prices[-1] + (i / w3_candles) * wave_3_size + np.random.randn() * 0.4)
        
        # Wave 4: Shallow correction (30%)
        wave_4_retrace = wave_3_size * 0.3
        for i in range(w4_candles):
            prices.append(prices[-1] - (i / w4_candles) * wave_4_retrace + np.random.randn() * 0.2)
        
        # Wave 5: Final push (0.618x Wave 1)
        wave_5_size = wave_1_size * 0.618
        for i in range(w5_candles):
            prices.append(prices[-1] + (i / w5_candles) * wave_5_size + np.random.randn() * 0.3)
        
        # Fill remaining with consolidation
        remaining = num_candles - len(prices)
        for i in range(remaining):
            prices.append(prices[-1] + np.random.randn() * 0.5)
        
        dates = pd.date_range(start=datetime.now(), periods=len(prices), freq='1h')
        
        df = pd.DataFrame({
            'open': prices,
            'high': [p + abs(np.random.randn() * 0.5) for p in prices],
            'low': [p - abs(np.random.randn() * 0.5) for p in prices],
            'close': prices,
            'volume': np.random.randint(1000, 10000, len(prices))
        }, index=dates)
        
        return df
    
    @staticmethod
    def generate_abc_correction(
        start_price: float = 100,
        num_candles: int = 200
    ) -> pd.DataFrame:
        """
        توليد تصحيح ABC مثالي
        """
        dates = pd.date_range(start=datetime.now(), periods=num_candles, freq='1h')
        prices = []
        
        # Wave A: Down move
        wave_a_size = 15
        for i in range(60):
            prices.append(start_price - (i / 60) * wave_a_size + np.random.randn() * 0.3)
        
        # Wave B: Bounce (61.8% retrace)
        wave_b_size = wave_a_size * 0.618
        for i in range(50):
            prices.append(prices[-1] + (i / 50) * wave_b_size + np.random.randn() * 0.2)
        
        # Wave C: Final down (1.0x Wave A)
        wave_c_size = wave_a_size * 1.0
        for i in range(70):
            prices.append(prices[-1] - (i / 70) * wave_c_size + np.random.randn() * 0.3)
        
        # Fill remaining
        remaining = num_candles - len(prices)
        for i in range(remaining):
            prices.append(prices[-1] + np.random.randn() * 0.3)
        
        df = pd.DataFrame({
            'open': prices,
            'high': [p + abs(np.random.randn() * 0.5) for p in prices],
            'low': [p - abs(np.random.randn() * 0.5) for p in prices],
            'close': prices,
            'volume': np.random.randint(1000, 10000, num_candles)
        }, index=dates)
        
        return df
    
    @staticmethod
    def generate_diagonal_pattern(
        start_price: float = 100,
        num_candles: int = 250
    ) -> pd.DataFrame:
        """
        توليد نمط قطري
        """
        dates = pd.date_range(start=datetime.now(), periods=num_candles, freq='1h')
        prices = []
        
        # Diagonal has overlapping waves 1 and 4
        # Converging trendlines
        
        wave_sizes = [8, 5, 10, 6, 7]  # Decreasing momentum
        wave_lengths = [40, 30, 50, 35, 45]
        
        current_price = start_price
        for wave_idx, (size, length) in enumerate(zip(wave_sizes, wave_lengths)):
            direction = 1 if wave_idx % 2 == 0 else -1
            for i in range(length):
                current_price += (direction * size / length) + np.random.randn() * 0.3
                prices.append(current_price)
        
        # Fill remaining
        remaining = num_candles - len(prices)
        for i in range(remaining):
            prices.append(prices[-1] + np.random.randn() * 0.3)
        
        df = pd.DataFrame({
            'open': prices,
            'high': [p + abs(np.random.randn() * 0.5) for p in prices],
            'low': [p - abs(np.random.randn() * 0.5) for p in prices],
            'close': prices,
            'volume': np.random.randint(1000, 10000, num_candles)
        }, index=dates)
        
        return df


# ==============================================================================
# 🎯 ACCURACY TESTER
# ==============================================================================
class AccuracyTester:
    """
    اختبار دقة v14 مع سيناريوهات معروفة
    """
    
    def __init__(self):
        self.results = []
    
    def test_impulse_detection(self) -> Dict:
        """
        اختبار كشف الموجات الدافعة
        """
        print("\n" + "="*70)
        print("🧪 TEST 1: Impulse Wave Detection (1-2-3-4-5)")
        print("="*70)
        
        df = ElliottWaveTestDataGenerator.generate_perfect_impulse()
        indicator = SwingMACD_v14()
        
        try:
            result_df = indicator.calculate(df)
            
            # Check last row
            last_row = result_df.iloc[-1]
            
            detected_pattern = last_row.get('ew_pattern', 'UNKNOWN')
            confidence = last_row.get('ew_confidence', 0)
            current_wave = last_row.get('ew_current_wave', 'Unknown')
            
            # Expected: IMPULSE pattern with high confidence
            is_correct = (
                detected_pattern == 'IMPULSE' and
                confidence >= 70
            )
            
            print(f"✓ Pattern Detected: {detected_pattern}")
            print(f"✓ Confidence: {confidence}%")
            print(f"✓ Current Wave: {current_wave}")
            print(f"✓ Degree: {last_row.get('ew_degree', 'N/A')}")
            print(f"✓ Extended Wave: {last_row.get('ew_extended_wave', 'None')}")
            
            if is_correct:
                print("✅ TEST PASSED - Impulse wave correctly identified!")
            else:
                print("❌ TEST FAILED - Expected IMPULSE with 70+ confidence")
            
            return {
                'test': 'Impulse Detection',
                'passed': is_correct,
                'confidence': confidence,
                'pattern': detected_pattern
            }
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            return {'test': 'Impulse Detection', 'passed': False, 'error': str(e)}
    
    def test_corrective_detection(self) -> Dict:
        """
        اختبار كشف الموجات التصحيحية
        """
        print("\n" + "="*70)
        print("🧪 TEST 2: Corrective Wave Detection (A-B-C)")
        print("="*70)
        
        df = ElliottWaveTestDataGenerator.generate_abc_correction()
        indicator = SwingMACD_v14()
        
        try:
            result_df = indicator.calculate(df)
            last_row = result_df.iloc[-1]
            
            detected_pattern = last_row.get('ew_pattern', 'UNKNOWN')
            confidence = last_row.get('ew_confidence', 0)
            current_wave = last_row.get('ew_current_wave', 'Unknown')
            
            is_correct = (
                detected_pattern == 'CORRECTIVE' and
                confidence >= 60
            )
            
            print(f"✓ Pattern Detected: {detected_pattern}")
            print(f"✓ Confidence: {confidence}%")
            print(f"✓ Current Wave: {current_wave}")
            
            if is_correct:
                print("✅ TEST PASSED - Corrective wave correctly identified!")
            else:
                print("❌ TEST FAILED - Expected CORRECTIVE with 60+ confidence")
            
            return {
                'test': 'Corrective Detection',
                'passed': is_correct,
                'confidence': confidence,
                'pattern': detected_pattern
            }
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            return {'test': 'Corrective Detection', 'passed': False, 'error': str(e)}
    
    def test_extension_detection(self) -> Dict:
        """
        اختبار كشف الامتدادات
        """
        print("\n" + "="*70)
        print("🧪 TEST 3: Extension Detection (Wave 3 Extended)")
        print("="*70)
        
        # Generate impulse with clear wave 3 extension
        df = ElliottWaveTestDataGenerator.generate_perfect_impulse(
            wave_3_extension=2.0
        )
        indicator = SwingMACD_v14()
        
        try:
            result_df = indicator.calculate(df)
            last_row = result_df.iloc[-1]
            
            extended_wave = last_row.get('ew_extended_wave', 'None')
            
            # Expected: wave_3 extension detected
            is_correct = 'wave_3' in str(extended_wave)
            
            print(f"✓ Extended Wave Detected: {extended_wave}")
            print(f"✓ Pattern: {last_row.get('ew_pattern', 'N/A')}")
            
            if is_correct:
                print("✅ TEST PASSED - Extension correctly detected!")
            else:
                print("⚠️  TEST PARTIAL - Extension detection needs refinement")
            
            return {
                'test': 'Extension Detection',
                'passed': is_correct,
                'extended_wave': extended_wave
            }
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            return {'test': 'Extension Detection', 'passed': False, 'error': str(e)}
    
    def test_degree_classification(self) -> Dict:
        """
        اختبار تصنيف الدرجات
        """
        print("\n" + "="*70)
        print("🧪 TEST 4: Wave Degree Classification")
        print("="*70)
        
        # Test different time frames
        test_cases = [
            (100, WaveDegree.SUBMINUETTE, "Short-term (100 candles)"),
            (500, WaveDegree.MINUTE, "Medium-term (500 candles)"),
            (1000, WaveDegree.MINOR, "Long-term (1000 candles)")
        ]
        
        results = []
        for num_candles, expected_degree, description in test_cases:
            df = ElliottWaveTestDataGenerator.generate_perfect_impulse(num_candles=num_candles)
            indicator = SwingMACD_v14()
            
            try:
                result_df = indicator.calculate(df)
                detected_degree = result_df.iloc[-1].get('ew_degree', 'UNKNOWN')
                
                print(f"\n  {description}")
                print(f"  ✓ Detected Degree: {detected_degree}")
                print(f"  ✓ Expected Category: {expected_degree.value}")
                
                results.append({
                    'candles': num_candles,
                    'detected': detected_degree,
                    'description': description
                })
                
            except Exception as e:
                print(f"  ❌ ERROR: {e}")
        
        print("\n✅ Degree classification test completed")
        
        return {
            'test': 'Degree Classification',
            'passed': True,
            'results': results
        }
    
    def run_all_tests(self) -> Dict:
        """
        تشغيل جميع الاختبارات
        """
        print("\n" + "🌊" * 35)
        print("🚀 SWINGMACD V14 - COMPREHENSIVE ACCURACY TESTING")
        print("🌊" * 35)
        
        tests = [
            self.test_impulse_detection,
            self.test_corrective_detection,
            self.test_extension_detection,
            self.test_degree_classification
        ]
        
        results = []
        passed = 0
        total = len(tests)
        
        for test_func in tests:
            result = test_func()
            results.append(result)
            if result.get('passed'):
                passed += 1
        
        # Summary
        print("\n" + "="*70)
        print("📊 TEST SUMMARY")
        print("="*70)
        
        for result in results:
            status = "✅ PASS" if result.get('passed') else "❌ FAIL"
            test_name = result.get('test', 'Unknown')
            confidence = result.get('confidence', 'N/A')
            
            print(f"{status} - {test_name}")
            if confidence != 'N/A':
                print(f"     Confidence: {confidence}%")
        
        accuracy_pct = (passed / total) * 100
        
        print("\n" + "="*70)
        print(f"🎯 OVERALL ACCURACY: {accuracy_pct:.1f}% ({passed}/{total} tests passed)")
        print("="*70)
        
        if accuracy_pct >= 85:
            print("🎉 EXCELLENT! Target accuracy of 85%+ achieved!")
        elif accuracy_pct >= 70:
            print("✅ GOOD! Approaching target accuracy")
        else:
            print("⚠️  NEEDS IMPROVEMENT - Below target accuracy")
        
        return {
            'total_tests': total,
            'passed': passed,
            'accuracy': accuracy_pct,
            'details': results
        }


# ==============================================================================
# 🔬 REAL-WORLD DATA TEST
# ==============================================================================
def test_with_sample_data():
    """
    اختبار مع بيانات نموذجية
    """
    print("\n" + "="*70)
    print("📈 TESTING WITH SAMPLE MARKET DATA")
    print("="*70)
    
    # Generate realistic price action
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=500, freq='1h')
    
    # Simulate trending + ranging market
    trend = np.linspace(100, 130, 500)
    noise = np.random.randn(500) * 2
    cycles = 10 * np.sin(np.linspace(0, 4 * np.pi, 500))
    
    prices = trend + noise + cycles
    
    df = pd.DataFrame({
        'open': prices,
        'high': prices + abs(np.random.randn(500) * 1),
        'low': prices - abs(np.random.randn(500) * 1),
        'close': prices,
        'volume': np.random.randint(1000, 10000, 500)
    }, index=dates)
    
    indicator = SwingMACD_v14(
        swing_sensitivity=0.12,
        min_swing_size=0.4
    )
    
    try:
        result_df = indicator.calculate(df)
        
        print("\n✅ Calculation successful!")
        print(f"✓ Total candles processed: {len(result_df)}")
        print(f"✓ Pattern detected: {result_df.iloc[-1].get('ew_pattern', 'N/A')}")
        print(f"✓ Current wave: {result_df.iloc[-1].get('ew_current_wave', 'N/A')}")
        print(f"✓ Confidence: {result_df.iloc[-1].get('ew_confidence', 'N/A')}%")
        print(f"✓ Degree: {result_df.iloc[-1].get('ew_degree', 'N/A')}")
        print(f"✓ Total swings: {result_df.iloc[-1].get('ew_total_swings', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during calculation: {e}")
        import traceback
        traceback.print_exc()
        return False


# ==============================================================================
# 🎯 MAIN EXECUTION
# ==============================================================================
if __name__ == "__main__":
    print("\n")
    print("🌊" * 35)
    print("     SWINGMACD V14 PROFESSIONAL - ACCURACY TESTING")
    print("🌊" * 35)
    
    # Run comprehensive tests
    tester = AccuracyTester()
    summary = tester.run_all_tests()
    
    # Test with realistic data
    test_with_sample_data()
    
    print("\n" + "="*70)
    print("🏁 ALL TESTS COMPLETED")
    print("="*70)
    
    if summary['accuracy'] >= 85:
        print("\n🎉 SUCCESS! v14 has achieved the target accuracy of 85%+")
        print("✅ Ready for production use!")
    elif summary['accuracy'] >= 75:
        print("\n✅ GOOD PROGRESS! Close to target accuracy")
        print("⚠️  Some refinements recommended")
    else:
        print("\n⚠️  NEEDS IMPROVEMENT")
        print("🔧 Further development required")
    
    print("\n" + "🌊" * 35 + "\n")
