"""
🛡️ نص التحقق السيادي - الإصدار الرابع (Sovereign V4 Verification)
--------------------------------------------------------------
يختبر هذا الملف التحسينات المنطقية للإصدار الرابع، بما في ذلك:
1. تصحيح عملية التطبيع (Normalization Fix) لمنع التكرار اللانهائي.
2. أولوية الحالات (State Priority) لضمان رصد التذبذب قبل الانهيار.
3. قانون حاجز الـ 50% المرتبط بالأمواج (Wave-Aware Barrier).
4. الحفاظ على كفاءة التسلسل الزمني (Chrono-Efficiency).
"""
import pandas as pd
import numpy as np
import sys
import os

# Add project root to path
# The script is in tests/, so project root is one level up.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4

def create_synthetic_market_data() -> pd.DataFrame:
    """
    إنشاء بيانات سوق اصطناعية للتحكم في سيناريوهات الاختبار.
    
    Returns:
        pd.DataFrame: جدول يحتوي على أسعار إغلاق وافتتاح وأحجام تداول عشوائية محكومة.
    """
    data = []
    base_price = 100.0
    
    # Generate 100 bars of varying price
    for i in range(100):
        data.append({'close': base_price, 'high': base_price+1, 'low': base_price-1, 'volume': 500})
        base_price += np.random.normal(0, 1)

    df = pd.DataFrame(data)
    df['histogram'] = 0.0
    return df

def test_normalization_fix() -> None:
    """
    اختبار تصحيح التطبيع (H -> HH).
    
    يتحقق من أن النظام لا يكرر تسمية القمم (Highs) بشكل خاطئ، بل يلتزم 
    بتسمية HH (قمة أعلى) فقط عند كسر القمة السابقة.
    """
    print("\n--- TEST 1: NORMALIZATION FIX (H -> HH ONLY) ---")
    sovereign = SwingMACD_Sovereign_V4()
    
    # Mock swings with H, HH, L, LL labels
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingPoint
    swings = [
        SwingPoint(0, 0, "High", "HIGH", 100, 1, structure="H"),
        SwingPoint(10, 10, "Low", "LOW", 90, -1, structure="LL"),
        SwingPoint(20, 20, "High", "HIGH", 110, 1, structure="HH")
    ]
    
    context = sovereign._derive_market_state(swings)
    # If fix works, 'H' becomes 'HH', but 'LL' stays 'LL'
    # norm_chain should be ['HH', 'LL', 'HH']
    print(f"Detected State: {context.state}")
    if context.state == "ZIGZAG_BULL":
        print("✅ SUCCESS: Normalization handled correctly.")
    else:
        print(f"❌ FAILURE: Unexpected state {context.state}")

def test_range_priority() -> None:
    """
    اختبار أولوية رصد مناطق التذبذب (Range Priority).
    
    يتحقق من أن النظام يميز 'المثلث المتعاقد' (Contracting Triangle) قبل 
    التحول لحالات التراجع التلقائي.
    """
    print("\n--- TEST 2: RANGE PRIORITY FIX ---")
    sovereign = SwingMACD_Sovereign_V4()
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingPoint
    
    # Contracting Triangle pattern: HH -> HL -> LH -> HL
    swings = [
        SwingPoint(0, 0, "High", "HIGH", 150, 1, structure="HH"),
        SwingPoint(10, 10, "Low", "LOW", 100, -1, structure="HL"),
        SwingPoint(20, 20, "High", "HIGH", 130, 1, structure="LH"),
        SwingPoint(30, 30, "Low", "LOW", 110, -1, structure="HL")
    ]
    
    context = sovereign._derive_market_state(swings)
    print(f"Detected State: {context.state}")
    if context.state == "RANGE_CONTRACTING":
        print("✅ SUCCESS: Range detected before Fallback.")
    else:
        print(f"❌ FAILURE: Range was masked by {context.state}")

def test_barrier_law() -> None:
    """
    اختبار قانون الـ 50% (Wave Barrier Law).
    
    يتحقق من أن أي تصحيح يتجاوز مستوى الـ 50% من الموجة الدافعة يتم 
    رصده كـ 'خرق' (Violation) للسيولة والزخم.
    """
    print("\n--- TEST 3: WAVE-AWARE 50% BARRIER ---")
    sovereign = SwingMACD_Sovereign_V4()
    from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingPoint
    
    # Impulse move: 100 -> 150 (Range 50)
    # Correction: 150 -> 120 (Retracement 30/50 = 60% > 50% SAFE)
    swings = [
        SwingPoint(0, 0, "Low", "LOW", 100, -1, structure="L"),
        SwingPoint(20, 20, "High", "HIGH", 150, 1, structure="H"),
        SwingPoint(30, 30, "Low", "LOW", 120, -1, structure="HL")
    ]
    
    is_safe = sovereign._check_50_percent_barrier(swings)
    print(f"Is 50% Barrier Safe: {is_safe}")
    if not is_safe:
        print("✅ SUCCESS: 60% retracement correctly flagged as Violation.")
    else:
        print("❌ FAILURE: Barrier incorrectly flagged as Safe.")

def run_all_tests():
    print("\n⚔️ SWINGMACD V4 SOVEREIGN VERIFICATION ⚔️")
    print("==========================================")
    test_normalization_fix()
    test_range_priority()
    test_barrier_law()
    print("\n==========================================")

if __name__ == "__main__":
    run_all_tests()
