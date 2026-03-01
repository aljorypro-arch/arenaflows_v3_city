
"""
⚖️ التحقق من القاضي السيادي - منطق الأمواج (Judge Sovereign Swing Verification)
------------------------------------------------------------------------
يختبر هذا الملف قدرة 'القاضي السيادي' على تحليل سياق السوق باستخدام بيانات 
حقيقية (Parquet) وإصدار أحكام (Verdicts) بناءً على مؤشر SwingMACD.
"""
import asyncio
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# إعداد المسارات - إضافة جذر المشروع
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# إضافة مسار المكتبة (للاحتياط)
swingmacd_path = os.path.join(project_root, 'src', 'libraries', 'indicators', 'swingmacd')
if swingmacd_path not in sys.path:
    sys.path.append(swingmacd_path)
    
from src.agents.Judge_Sovereign_Swing import Judge_Sovereign_Swing
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

# 🧪 MOCK CLASSES
class MockBus:
    """ناقل رسائل وهمي لاختبار التواصل بين الوكلاء."""
    def subscribe(self, *args): pass
    def publish(self, *args): pass

class MockMarket:
    """سوق وهمي يقوم بحقن بيانات الـ Parquet داخل الوكيل المختبر."""
    def __init__(self, data_15m, data_5m):
        self.data_15m = data_15m
        self.data_5m = data_5m
        
    async def get_candles(self, symbol, timeframe, limit=100):
        # هذه الدالة لن تُستخدم فعلياً لأننا سنقوم بعمل Override لـ get_df
        return pd.DataFrame()

def load_parquet_data(symbol: str = "BTCUSDT", limit: int = 500) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    جلب البيانات الحقيقية من قاعدة بيانات Parquet للمحاكاة الدقيقة.
    
    Args:
        symbol (str): رمز الزوج المراد جلب بياناته.
        limit (int): عدد الشموع المراد جلبها.
        
    Returns:
        tuple[pd.DataFrame, pd.DataFrame]: بيانات بإطار 15 دقيقة و 5 دقائق.
    """
    base_path = os.path.join(project_root, 'data', 'parquet_db')
    
    file_15m = os.path.join(base_path, f"{symbol}_15m.parquet")
    file_5m = os.path.join(base_path, f"{symbol}_5m.parquet")
    
    if not os.path.exists(file_15m) or not os.path.exists(file_5m):
        raise FileNotFoundError(f"Missing data files in {base_path}")
        
    df_15m = pd.read_parquet(file_15m).tail(limit)
    df_5m = pd.read_parquet(file_5m).tail(limit)
    
    # التأكد من وجود timestamp
    for df in [df_15m, df_5m]:
        if 'timestamp' not in df.columns and isinstance(df.index, pd.DatetimeIndex):
            df['timestamp'] = df.index
            
    return df_15m, df_5m

async def main() -> None:
    """
    الدالة الرئيسية لتشغيل التحقق القضائي.
    
    المراحل:
    1. جلب البيانات الحقيقية.
    2. تهيئة القاضي وربطه بالسوق الوهمي.
    3. إصدار التقرير القضائي النهائي.
    """
    print("🔬 STARTING VERIFICATION: Judge_Sovereign_Swing (Real Data)")
    
    try:
        # 1. إعداد البيانات الحقيقية
        print("📊 Loading Real Data from Parquet DB...")
        df_15m, df_5m = load_parquet_data("BTCUSDT", limit=500)
        
        print(f"   Loaded 15m: {len(df_15m)} candles (Last: {df_15m['timestamp'].iloc[-1]})")
        print(f"   Loaded 5m: {len(df_5m)} candles (Last: {df_5m['timestamp'].iloc[-1]})")

        # 2. تهيئة القاضي
        bus = MockBus()
        judge = Judge_Sovereign_Swing("Judge_Sovereign", bus)
        
        # حقن البيانات (Manual Override)
        # القاضي يطلب 200 شمعة، ونحن مررنا 500 للتأكد من كفاية البيانات للحسابات
        judge.market = MockMarket(df_15m, df_5m)
        
        def mock_get_df(symbol, timeframe='5m', limit=200):
            if timeframe == '15m': return df_15m.tail(limit)
            return df_5m.tail(limit)
        
        judge.get_df = mock_get_df
    
        await judge.setup()
        
        # 3. تشغيل الحكم
        print("⚖️  Analyzing Market Context & Asking for Verdict...")
        verdict = await judge.get_verdict("BTCUSDT")
        
        print("\n📝 VERDICT REPORT:")
        print(f"   Date      : {datetime.now()}")
        print(f"   Direction : {verdict['direction']}")
        print(f"   Confidence: {verdict['confidence']}%")
        print(f"   Comment   : {verdict['comment']}")
        
        print("\n✅ Verification Complete.")
        
    except Exception as e:
        print(f"\n❌ Verification Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
