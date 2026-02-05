import asyncio
import pandas as pd
import httpx
import sys
import os

# إضافة مسار المشروع للتمكن من الاستيراد
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.plugins.wave_agent.wave_engine import WaveCounterAdapter

async def run_wave_power_test():
    print("🌊 [Sovereign Wave Power Test] - جارٍ استدعاء جبروت الأمواج...")
    
    adapter = WaveCounterAdapter()
    symbol = "BTCUSDT"
    interval = "15m"
    
    # 1. جلب بيانات حية من بينانس (آخر 500 شمعة)
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=500"
    
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url)
            if resp.status_code != 200:
                print(f"❌ فشل جلب البيانات: {resp.status_code}")
                return
            
            data = resp.json()
            
        # تحويل البيانات إلى DataFrame
        df = pd.DataFrame(data, columns=[
            'timestamp', 'open', 'high', 'low', 'close', 'volume', 
            'close_time', 'quote_av', 'trades', 'tb_base_av', 'tb_quote_av', 'ignore'
        ])
        
        # تحويل الأنواع
        for col in ['open', 'high', 'low', 'close', 'volume']:
            df[col] = df[col].astype(float)
            
        print(f"✅ تم جلب {len(df)} شمعة لـ {symbol} ({interval})")
        
        # 2. تشغيل المحرك الموجي السيادي
        print("⚙️ جارٍ تحليل الهيكلية السعرية والموجية...")
        result = adapter.count(df, interval)
        
        # 3. عرض النتائج (الجبروت)
        print("\n" + "="*50)
        print(f"🏛️ مخرجات قاضي الموجات لـ {symbol}")
        print("="*50)
        print(f"🌊 عدّاد الموجات (Wave Count):  {result['wave']}")
        print(f"🌀 الطور الحالي (Phase):        {result['phase']}")
        print(f"↗️ الاتجاه (Direction):         {result['direction']}")
        print(f"🛡️ الثقة (Confidence):         {result['confidence']}")
        print(f"📍 التأرجحات المكتشفة (Swings): {result['swings_found']}")
        print("="*50)
        
        # تفسير سيادي
        if result['direction'] == "BULLISH":
            print("🚀 التفسير: القوة في يد المشترين. نحن في طور اندفاع صاعد.")
        elif result['direction'] == "BEARISH":
            print("📉 التفسير: السيادة للدببة. الهيكلية تشير إلى هبوط قادم.")
        else:
            print("⚖️ التفسير: السوق في حالة توازن أو انتظار.")
            
    except Exception as e:
        print(f"❌ خطأ تقني أثناء الاختبار: {e}")

if __name__ == "__main__":
    asyncio.run(run_wave_power_test())
