
import math

class VectorMath:
    def calculate_ratio(self, dx1, dy1, dx2, dy2):
        wetra1 = math.sqrt(dx1**2 + dy1**2)
        wetra2 = math.sqrt(dx2**2 + dy2**2)
        return wetra2 / wetra1 if wetra1 > 0 else 0

print("Starting Momentum Ratio Test...", flush=True)

try:
    with open("momentum_results.txt", "w") as f:
        f.write("Momentum Ratio Test Log\n")
        
        # Test Case 1: Increasing Momentum (Expansion)
        # Wage 1: 3x4 (Hyp=5)
        # Wave 2: 6x8 (Hyp=10)
        # Ratio should be 2.0
        r1 = VectorMath().calculate_ratio(3, 4, 6, 8)
        f.write(f"Test 1 (Explosive): Ratio={r1:.2f} | Expected=2.00\n")
        
        # Test Case 2: Decreasing Momentum (Decay)
        # Wave 1: 10x10 (Hyp=14.14)
        # Wave 2: 10x2 (Hyp=10.2)
        # Ratio < 1.0
        r2 = VectorMath().calculate_ratio(10, 10, 10, 2)
        f.write(f"Test 2 (Decay): Ratio={r2:.2f} | Expected < 1.0\n")
        
        f.write("Done.\n")
        
    print("Test Completed. Check momentum_results.txt", flush=True)

except Exception as e:
    with open("momentum_error.txt", "w") as f:
        f.write(str(e))
