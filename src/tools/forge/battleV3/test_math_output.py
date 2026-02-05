
import math

class VectorMath:
    def calculate(self, dx, dy):
        return math.sqrt(dx**2 + dy**2)

print("Starting Math Test...", flush=True)

try:
    with open("math_results.txt", "w") as f:
        f.write("Math Test Log\n")
        
        # Test Case 1: 3-4-5 Triangle
        h1 = math.sqrt(3**2 + 4**2)
        f.write(f"Test 1 (3,4): Hypotenuse={h1} | Expected=5.0\n")
        
        # Test Case 2: User Scenario (Skip Logic Simulation)
        # Point A (0, 100) -> Point B (2, 110) -> Hyp = sqrt(2^2 + 10^2) = sqrt(104) ~= 10.2
        h2 = math.sqrt(2**2 + 10**2)
        f.write(f"Test 2 (2,10): Hypotenuse={h2:.4f}\n")
        
        f.write("Done.\n")
        
    print("Math Test Completed. Check math_results.txt", flush=True)

except Exception as e:
    with open("math_error.txt", "w") as f:
        f.write(str(e))
