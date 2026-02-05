
import sys
import os
import asyncio
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.data.data_downloader import DataDownloader

async def download_round(downloader, round_name, start_date, end_date):
    print(f"\n⬇️ Downloading {round_name}: {start_date} -> {end_date} (15m)")
    try:
        # نحمل الفترات بهامش يومين للتأكد
        # نطلب 1m لأن DataVault يحتاجها كمرجع أساسي
        await downloader.download_data(
            symbol="BTCUSDT",
            interval="1m",
            start_date=start_date,
            end_date=end_date
        )
        print(f"✅ {round_name} Downloaded.")
    except Exception as e:
        print(f"❌ Failed {round_name}: {e}")

async def main():
    downloader = DataDownloader()
    
    print("⚔️ SOVEREIGN CHALLENGE DATA INJECTION ⚔️")
    
    # 1. Panic Mode (Crash) - 2020-03-05 to 2020-03-25 (Margin Added)
    await download_round(downloader, "ROUND 1 (Crash)", "2020-03-05", "2020-03-25")
    
    # 2. Chop Hell - 2024-03-28 to 2024-07-02 (Margin Added)
    await download_round(downloader, "ROUND 2 (Chop)", "2024-03-28", "2024-07-02")
    
    # 3. Trend Heaven - 2020-09-28 to 2021-02-18 (Margin Added)
    await download_round(downloader, "ROUND 3 (Trend)", "2020-09-28", "2021-02-18")
    
    print("\n✅ All Data Injection Requests Completed.")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
