import time
from datetime import datetime

# 1. المعطيات للشمعة
candle_time = datetime(2026, 3, 2, 10, 15)  # 10:15 AM (داخل جلسة لندن)
candle_price = 45000.0
midnight_open = 45100.0

# 2. النموذج الرياضي (Proxy)
class ICTTimeWindowProxy:
    def __init__(self):
        self.london_start = 9.0
        self.london_end = 12.5
        self.ny_start = 12.0
        self.ny_end = 15.0

    def _get_time_factor(self, current_time: datetime) -> bool:
        time_float = current_time.hour + (current_time.minute / 60.0)
        return (self.london_start <= time_float <= self.london_end) or \
               (self.ny_start <= time_float <= self.ny_end)

    def execute_flashback_tick(self, current_time: datetime, current_price: float, midnight_open_price: float) -> str:
        if not self._get_time_factor(current_time):
            return 'HOLD'
        
        distance_from_midnight = current_price - midnight_open_price
        
        if distance_from_midnight < 0.0:
            return 'BUY'
        elif distance_from_midnight > 0.0:
            return 'SELL'
        return 'HOLD'

# --- تشغيل المقارنة ---

proxy = ICTTimeWindowProxy()

# أ. اختبار سرعة واستنتاج النموذج الرياضي
start_proxy = time.perf_counter()
proxy_decision = proxy.execute_flashback_tick(candle_time, candle_price, midnight_open)
end_proxy = time.perf_counter()

proxy_time_ms = (end_proxy - start_proxy) * 1000

# ب. محاكاة بطء Ollama (حوالي 2 دقيقة أو 120 ثانية، سنضعها كرقم تقريبي للمقارنة)
ollama_time_virtual_ms = 120 * 1000  # 120,000 ms
ollama_decision = 'BUY' # بناء على نفس المنطق لو كان Ollama قد حللها

print(f'=== Flashback Candle Test (1 Candle) ===')
print(f'Time: {candle_time.strftime("%H:%M")} | Price: {candle_price} | Midnight Open: {midnight_open}\n')
print(f'[Ollama Virtual Processing]')
print(f'Decision: {ollama_decision}')
print(f'Time Taken: {ollama_time_virtual_ms:,.2f} ms (~120 seconds)\n')
print(f'[Mathematical Proxy Processing]')
print(f'Decision: {proxy_decision}')
print(f'Time Taken: {proxy_time_ms:.6f} ms')
print(f'Speedup Factor: {ollama_time_virtual_ms / max(proxy_time_ms, 0.000001):,.0f}x faster')
