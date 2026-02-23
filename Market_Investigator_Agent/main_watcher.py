import json
import time
import os
from collections import deque
from datetime import datetime

from price_monitor import PriceMonitor
from event_logger import log_event
from context_collector import ContextCollector

# تحميل الإعدادات
config_path = "config.json"
if not os.path.exists(config_path):
    print("❌ Config file not found!")
    exit(1)

with open(config_path) as f:
    config = json.load(f)

monitor = PriceMonitor(config)
collector = ContextCollector()

price_window = deque()

WINDOW_SECONDS = config["window_minutes"] * 60
TRIGGER = config["trigger_percent"]

print("👁 Market Investigator Started (Phase-2 Active)...")

while True:
    try:
        price = monitor.get_price()
        now = time.time()

        price_window.append((now, price))

        # تنظيف النافذة الزمنية
        while price_window and now - price_window[0][0] > WINDOW_SECONDS:
            price_window.popleft()

        if len(price_window) > 2:
            old_price = price_window[0][1]
            change = ((price - old_price) / old_price) * 100

            if abs(change) >= TRIGGER:
                # 1. تحديد الحدث
                event = {
                    "type": "PRICE_SPIKE",
                    "direction": "UP" if change > 0 else "DOWN",
                    "change_percent": round(change, 3),
                    "start_price": old_price,
                    "current_price": price,
                    "detected_at": datetime.utcnow().isoformat()
                }

                # 2. تسجيل الحدث العام
                log_event(event)

                # 3. تفعيل جامع الأدلة
                folder_path = collector.collect(event)

                # 4. 🔥 تفعيل عقل المحقق (المرحلة الثالثة)
                from investigator_brain import InvestigatorBrain
                brain = InvestigatorBrain()
                asyncio.run(brain.investigate(folder_path))

                # تفريغ النافذة لمنع التكرار المباشر
                price_window.clear()

        time.sleep(config["timeframe_seconds"])

    except Exception as e:
        print(f"⚠️ System Error: {e}")
        time.sleep(5)
