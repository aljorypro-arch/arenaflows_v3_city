
import sys
import os
import math

# Mock Wave Structure
waves = [
   {'type': 'UP', 'start_idx': 0, 'end_idx': 10, 'start_price': 100, 'end_price': 120}, # Prev Impulse (Strong)
   {'type': 'DOWN', 'start_idx': 10, 'end_idx': 15, 'start_price': 120, 'end_price': 110}, # Correction
   {'type': 'UP', 'start_idx': 15, 'end_idx': 25, 'start_price': 110}, # Current (Developing)
]

# Scenario: Current Price = 125 (Higher High), but Time took same/longer?
current_price = 125 
current_len = 10 # Same duration
# Wetra 1: dx=10, dy=20 -> sqrt(100+400) = 22.36
# Wetra 2: dx=10, dy=15 (125-110) -> sqrt(100+225) = 18.02

w_prev = waves[0]
w_curr = waves[2]

dx_prev = w_prev['end_idx'] - w_prev['start_idx']
dy_prev = abs(w_prev['end_price'] - w_prev['start_price'])
wetra_prev = math.sqrt(dx_prev**2 + dy_prev**2)

dx_curr = current_len
dy_curr = abs(current_price - w_curr['start_price'])
wetra_curr = math.sqrt(dx_curr**2 + dy_curr**2)

ratio = wetra_curr / wetra_prev

print(f"Prev Wetra: {wetra_prev:.2f}")
print(f"Curr Wetra: {wetra_curr:.2f}")
print(f"Ratio: {ratio:.2f}")

if current_price > w_prev['end_price'] and ratio < 1.0:
    print("📉 RESULT: DIVERGENCE DETECTED (Correct Logic)")
else:
    print("❌ RESULT: FAILED TO DETECT DIVERGENCE")
