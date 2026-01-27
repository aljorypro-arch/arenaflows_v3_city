
from dataclasses import dataclass
import math

@dataclass
class WaveStation_v2:
    start_index: int
    end_index: int
    type: str 
    price_start: float
    price_end: float
    # Extras
    start_time: any = None
    end_time: any = None
    price_peak: float = 0.0
    histogram_sum: float = 0.0
    histogram_peak: float = 0.0
    is_trap_candidate: bool = False
    trap_score: float = 0.0
    retracement_ratio: float = 0.0

# Mock Waves
waves = [
    WaveStation_v2(start_index=0, end_index=10, type='UP', price_start=100, price_end=120),    # Strong Impulse
    WaveStation_v2(start_index=10, end_index=15, type='DOWN', price_start=120, price_end=110), # Correction
    WaveStation_v2(start_index=15, end_index=25, type='UP', price_start=110, price_end=125),   # Weak Impulse (Longer time for less gain?)
]

# Logic Snippet
w_prev = waves[0]
w_curr = waves[2]

def get_wave_metrics(w):
    dx = max(1, w.end_index - w.start_index)
    dy = abs(w.price_end - w.price_start)
    wetra = math.sqrt(dx**2 + dy**2)
    velocity = dy / dx
    return wetra, velocity

wetra_prev, vel_prev = get_wave_metrics(w_prev)
wetra_curr, vel_curr = get_wave_metrics(w_curr)

lines = []
lines.append(f"Prev: W={wetra_prev:.2f}, V={vel_prev:.2f}")
lines.append(f"Curr: W={wetra_curr:.2f}, V={vel_curr:.2f}")

ratio_wetra = wetra_curr / wetra_prev
ratio_vel = vel_curr / vel_prev

lines.append(f"Ratio Wetra: {ratio_wetra:.2f}")
lines.append(f"Ratio Vel:   {ratio_vel:.2f}")

# Reversal Logic Check
current_price = 124 
last_wave_type = w_curr.type
is_reversing_down = (last_wave_type == 'UP' and current_price < w_curr.price_end)
lines.append(f"Reversing Down? {is_reversing_down}")

composite_weakness = ratio_wetra < 0.90 or ratio_vel < 0.80

if composite_weakness and is_reversing_down:
    lines.append("✅ DUAL-CORE TANAQOD DETECTED (Logic Works)")
else:
    lines.append("❌ NO SIGNAL (Check conditions)")

with open("verify_result.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
