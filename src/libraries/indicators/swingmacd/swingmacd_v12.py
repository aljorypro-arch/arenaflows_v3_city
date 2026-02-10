"""
🧪 اختبار SwingMACD v12 - مقارنة الأداء وموجات إليوت
"""

import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta

# استيراد النسخة الجديدة
try:
    from swingmacd_v12_optimized import SwingMACD_v12
    print("✅ تم تحميل SwingMACD v12")
except Exception as e:
    print(f"❌ خطأ في التحميل: {e}")
    exit()


def create_sample_data(periods=1000, start_price=100):
    """
    إنشاء بيانات عينة واقعية مع موجات إليوت
    """
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', periods=periods, freq='1H')
    
    # محاكاة حركة سعر مع نمط موجات
    price_changes = []
    
    # Wave 1: صعود
    price_changes.extend(np.random.randn(100) * 0.3 + 0.5)
    
    # Wave 2: تصحيح 61.8%
    price_changes.extend(np.random.randn(50) * 0.2 - 0.3)
    
    # Wave 3: صعود قوي (أطول موجة)
    price_changes.extend(np.random.randn(150) * 0.4 + 0.7)
    
    # Wave 4: تصحيح خفيف
    price_changes.extend(np.random.randn(40) * 0.15 - 0.2)
    
    # Wave 5: صعود نهائي
    price_changes.extend(np.random.randn(100) * 0.3 + 0.4)
    
    # املأ الباقي بحركة عشوائية
    remaining = periods - len(price_changes)
    if remaining > 0:
        price_changes.extend(np.random.randn(remaining) * 0.3)
    
    # بناء السعر التراكمي
    closes = start_price + np.cumsum(price_changes[:periods])
    
    df = pd.DataFrame({
        'close': closes,
        'high': closes + np.abs(np.random.randn(periods) * 0.3),
        'low': closes - np.abs(np.random.randn(periods) * 0.3),
        'volume': np.random.randint(1000, 10000, periods)
    }, index=dates)
    
    return df


def test_performance():
    """
    اختبار الأداء
    """
    print("\n" + "="*70)
    print("⚡ اختبار الأداء - SwingMACD v12")
    print("="*70)
    
    sizes = [100, 500, 1000, 2000]
    
    for size in sizes:
        df = create_sample_data(periods=size)
        analyzer = SwingMACD_v12()
        
        # قياس الوقت
        start = time.time()
        iterations = 10
        
        for _ in range(iterations):
            results = analyzer.calculate(df)
        
        elapsed = time.time() - start
        avg_time = elapsed / iterations
        speed = size / avg_time
        
        print(f"\n📊 حجم البيانات: {size} شمعة")
        print(f"   زمن التنفيذ: {avg_time*1000:.2f} ms")
        print(f"   السرعة: {speed:.0f} شمعة/ثانية")


def test_elliott_waves():
    """
    اختبار كشف موجات إليوت
    """
    print("\n" + "="*70)
    print("🌊 اختبار كشف موجات إليوت")
    print("="*70)
    
    df = create_sample_data(periods=500)
    analyzer = SwingMACD_v12()
    
    results = analyzer.calculate(df)
    
    if not results:
        print("❌ لا توجد نتائج")
        return
    
    last = results[-1]
    
    print("\n📈 معلومات MACD الأساسية:")
    print(f"   MACD: {last['macd']:.4f}")
    print(f"   Signal: {last['signal']:.4f}")
    print(f"   Histogram: {last['histogram']:.4f}")
    print(f"   Color: {last['color']}")
    
    # حالة السوق
    if 'market_state' in last:
        print("\n📊 حالة السوق:")
        state = last['market_state']
        print(f"   الاتجاه: {state['trend']}")
        print(f"   قوة الاتجاه: {state['trend_strength_pct']:.2f}%")
        print(f"   الموجة: {state['wave']}")
        print(f"   الزخم: {state['momentum']} (نقاط: {state['momentum_score']:.4f})")
        print(f"   نية السوق: {state['market_intent']}")
        print(f"   الاختلاف: {state['divergence']}")
        print(f"   الأشرطة منذ التغيير: {state['bars_since_change']}")
    
    # تحليل موجات إليوت
    if 'elliott_wave' in last:
        print("\n🌊 تحليل موجات إليوت:")
        ew = last['elliott_wave']
        
        print(f"   الموجة الحالية: {ew['current_wave']}")
        print(f"   درجة الموجة: {ew['wave_degree']}")
        print(f"   نوع الموجة: {ew['impulsive_or_corrective']}")
        print(f"   مستوى الثقة: {ew['pattern_confidence']}")
        
        # نسب فيبوناتشي
        if ew['fibonacci_confluence']:
            print("\n   📐 نسب فيبوناتشي المكتشفة:")
            for fib in ew['fibonacci_confluence']:
                print(f"      • {fib['wave']}: {fib['ratio']} (فعلي: {fib['actual']}) - ثقة: {fib['confidence']}")
        
        # التوقعات
        if ew['next_wave_target']:
            target = ew['next_wave_target']
            print(f"\n   🎯 توقع الموجة القادمة:")
            print(f"      الاتجاه: {target['direction']}")
            print(f"      السعر الأساسي: ${target['base_price']:.2f}")
            print(f"      الأهداف المحتملة:")
            for t in target['targets']:
                print(f"         • نسبة {t['ratio']}: ${t['price']:.2f}")


def test_swing_detection():
    """
    اختبار كشف نقاط السوينج
    """
    print("\n" + "="*70)
    print("📍 اختبار كشف نقاط السوينج")
    print("="*70)
    
    df = create_sample_data(periods=200)
    analyzer = SwingMACD_v12()
    
    results = analyzer.calculate(df)
    
    # عد نقاط السوينج
    high_swings = [r for r in results if r['swing_type'] == 'High Swing']
    low_swings = [r for r in results if r['swing_type'] == 'Low Swing']
    
    print(f"\n📊 إحصائيات السوينج:")
    print(f"   إجمالي الشموع: {len(results)}")
    print(f"   نقاط السوينج العليا: {len(high_swings)}")
    print(f"   نقاط السوينج السفلى: {len(low_swings)}")
    print(f"   إجمالي النقاط: {len(high_swings) + len(low_swings)}")
    
    # عرض آخر 3 نقاط سوينج
    all_swings = [r for r in results if r['swing_type'] is not None]
    
    if all_swings:
        print(f"\n📌 آخر {min(3, len(all_swings))} نقاط سوينج:")
        for swing in all_swings[-3:]:
            print(f"   • {swing['swing_type']}: ${swing['price_at_swing']:.2f} (هستوجرام: {swing['hist_at_swing']:.4f})")


def test_different_timeframes():
    """
    اختبار على أطر زمنية مختلفة
    """
    print("\n" + "="*70)
    print("⏰ اختبار على أطر زمنية مختلفة")
    print("="*70)
    
    timeframes = {
        'سكالبينج (5 دقائق)': (8, 17, 9),
        'تداول يومي (1 ساعة)': (12, 26, 9),
        'سوينج (4 ساعات)': (12, 26, 9),
        'طويل المدى (يومي)': (19, 39, 9)
    }
    
    df = create_sample_data(periods=500)
    
    for tf_name, (fast, slow, signal) in timeframes.items():
        analyzer = SwingMACD_v12(fast=fast, slow=slow, signal=signal)
        results = analyzer.calculate(df)
        
        if results:
            last = results[-1]
            print(f"\n📊 {tf_name}:")
            print(f"   MACD: {last['macd']:.4f}")
            print(f"   Histogram: {last['histogram']:.4f}")
            
            if 'market_state' in last:
                print(f"   نية السوق: {last['market_state']['market_intent']}")


def run_all_tests():
    """
    تشغيل جميع الاختبارات
    """
    print("\n" + "🧪"*35)
    print("   اختبارات SwingMACD v12 - النسخة المحسّنة")
    print("🧪"*35)
    
    try:
        test_performance()
        test_swing_detection()
        test_elliott_waves()
        test_different_timeframes()
        
        print("\n" + "="*70)
        print("✅ جميع الاختبارات اكتملت بنجاح!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ خطأ أثناء الاختبار: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
