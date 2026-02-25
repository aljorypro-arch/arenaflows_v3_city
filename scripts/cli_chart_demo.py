"""
📊 ArenaFlows CLI Chart Demo
===========================
عرض شموع BTCUSDT الملونة داخل الطرفية باستخدام Plotext.
"""
import plotext as plt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_sample_data(n=50):
    """توليد بيانات وهمية للمعاينة."""
    dates = [datetime.now() - timedelta(minutes=15*i) for i in range(n)]
    dates.reverse()
    
    # محاكاة حركة سعرية
    prices = [65000]
    for _ in range(n-1):
        prices.append(prices[-1] + np.random.normal(0, 100))
    
    open_p = prices
    close_p = [p + np.random.normal(0, 50) for p in prices]
    high_p = [max(o, c) + abs(np.random.normal(0, 30)) for o, c in zip(open_p, close_p)]
    low_p = [min(o, c) - abs(np.random.normal(0, 30)) for o, c in zip(open_p, close_p)]
    
    return {
        "date": [d.strftime("%H:%M") for d in dates],
        "Open": open_p,
        "High": high_p,
        "Low": low_p,
        "Close": close_p
    }

def show_chart():
    data = generate_sample_data()
    indices = list(range(len(data["date"])))
    
    plt.clf()
    plt.theme("dark")
    plt.title("🚀 ArenaFlows Sovereign Chart (CLI Demo) - BTCUSDT 15m")
    
    # رسم الشموع اليابانية باستخدام أرقام تسلسلية
    plt.candlestick(indices, data)
    
    # تحسين المظهر واستخدام الأوقات كملصقات
    plt.xlabel("Time Samples")
    plt.ylabel("Price (USDT)")
    plt.xticks(indices[::5], data["date"][::5])
    plt.grid(True)
    
    plt.show()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--chart", action="store_true", help="Show the chart")
    args = parser.parse_known_args()[0]
    
    if args.chart:
        show_chart()
    else:
        print("💡 لتشغيل الشارت، أضف خيار --chart")
        print("مثال: python scripts/cli_chart_demo.py --chart")
