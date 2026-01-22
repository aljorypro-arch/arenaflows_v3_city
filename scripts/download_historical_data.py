"""
سكربت سيادي لتحميل البيانات التاريخية من Binance
يقوم بتحميل بيانات 1 دقيقة لعملات محددة وحفظها في قاعدة بيانات Parquet
"""
import os
import pandas as pd
from datetime import datetime, timedelta
from binance.client import Client
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger("SovereignDataDownloader")


class SovereignDataDownloader:
    """محمل البيانات التاريخية السيادي"""
    
    def __init__(self, output_dir: str = "data/parquet_db"):
        self.output_dir = output_dir
        self.client = Client()  # لا يحتاج API keys للبيانات العامة
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            logger.info(f"📁 تم إنشاء المسار السيادي: {output_dir}")
    
    def download_symbol_data(
        self, 
        symbol: str, 
        interval: str = "1m",
        days_back: int = 7
    ) -> pd.DataFrame:
        """
        تحميل بيانات رمز معين
        
        Args:
            symbol: رمز العملة (مثل BTCUSDT)
            interval: الفاصل الزمني (1m, 5m, 15m, 1h, etc.)
            days_back: عدد الأيام للرجوع للخلف
        
        Returns:
            DataFrame يحتوي على البيانات التاريخية
        """
        logger.info(f"🔽 بدء تحميل بيانات {symbol} - الفترة: {days_back} أيام")
        
        # حساب نطاق التواريخ
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days_back)
        
        # تحويل إلى timestamp بالميلي ثانية
        start_str = str(int(start_time.timestamp() * 1000))
        end_str = str(int(end_time.timestamp() * 1000))
        
        # تحميل البيانات
        try:
            klines = self.client.get_historical_klines(
                symbol=symbol,
                interval=interval,
                start_str=start_str,
                end_str=end_str
            )
            
            # تحويل إلى DataFrame
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                'taker_buy_quote', 'ignore'
            ])
            
            # تحويل الأنواع
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            # الاحتفاظ بالأعمدة المهمة فقط
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            logger.info(f"✅ تم تحميل {len(df)} شمعة لـ {symbol}")
            logger.info(f"📅 الفترة: {df['timestamp'].min()} إلى {df['timestamp'].max()}")
            
            return df
            
        except Exception as e:
            logger.error(f"❌ فشل تحميل بيانات {symbol}: {e}")
            raise
    
    def save_to_parquet(self, df: pd.DataFrame, symbol: str, interval: str = "1m"):
        """
        حفظ البيانات في ملف Parquet
        
        Args:
            df: DataFrame يحتوي على البيانات
            symbol: رمز العملة
            interval: الفاصل الزمني
        """
        filename = f"{symbol}_{interval}.parquet"
        filepath = os.path.join(self.output_dir, filename)
        
        df.to_parquet(filepath, index=False, engine='pyarrow')
        
        file_size = os.path.getsize(filepath) / (1024 * 1024)  # MB
        logger.info(f"💾 تم حفظ البيانات في: {filepath}")
        logger.info(f"📊 حجم الملف: {file_size:.2f} MB")
    
    def download_and_save(self, symbol: str, interval: str = "1m", days_back: int = 7):
        """تحميل وحفظ بيانات رمز معين"""
        df = self.download_symbol_data(symbol, interval=interval, days_back=days_back)
        self.save_to_parquet(df, symbol, interval=interval)
        return df


def main():
    """الدالة الرئيسية"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Sovereign Data Downloader")
    parser.add_argument("--symbol", type=str, default="BTCUSDT,ETHUSDT", help="Comma separated symbols")
    parser.add_argument("--interval", type=str, default="1m", help="Candle interval (e.g. 1m, 5m, 1h)")
    parser.add_argument("--days", type=int, default=7, help="Days back to download")
    
    args = parser.parse_args()
    
    logger.info("=" * 60)
    logger.info("🏛️ محمل البيانات التاريخية السيادي")
    logger.info("=" * 60)
    
    downloader = SovereignDataDownloader(output_dir="data/parquet_db")
    
    symbols = [s.strip().upper() for s in args.symbol.split(",")]
    
    for symbol in symbols:
        try:
            downloader.download_and_save(symbol, interval=args.interval, days_back=args.days)
            logger.info(f"✅ اكتمل تحميل {symbol} ({args.interval})")
            logger.info("-" * 60)
        except Exception as e:
            logger.error(f"❌ فشل تحميل {symbol}: {e}")
    
    logger.info("=" * 60)
    logger.info("🎉 اكتمل تحميل جميع البيانات السيادية!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
