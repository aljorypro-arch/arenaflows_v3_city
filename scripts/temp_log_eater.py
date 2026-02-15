
import re
import sys

log_file = r"D:/SovereignCanvas/arenaflows_v2_city/logs/reign_v3_event.log"
prices = []

print(f"Opening log: {log_file}")
try:
    with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            # We want ALL data from start to finish
            # Look specifically for BTCUSDT candle closes or price updates
            # Pattern in log: "🕯️ إغلاق شمعة BTCUSDT 5m: 96500.0" OR "Price: 96500.0"
            
            # 1. Try to catch candle close (Most accurate)
            match_candle = re.search(r"BTCUSDT.*5m:\s*(\d+\.?\d*)", line)
            if match_candle:
                prices.append(float(match_candle.group(1)))
                continue

            # 2. Backup: Try updates to dashboard "Price: 96500.0"
            if "Price:" in line:
                match_price = re.search(r"Price:\s*(\d+\.?\d*)", line)
                if match_price:
                    prices.append(float(match_price.group(1)))
except FileNotFoundError:
    print("Error: Log file not found")
    sys.exit(1)

if not prices:
    print("No prices found in range.")
else:
    high = max(prices)
    low = min(prices)
    ratio = ((high - low) / low) * 100
    print(f"=== Report ===")
    print(f"High: {high}")
    print(f"Low: {low}")
    print(f"Volatility: {ratio:.4f}%")
