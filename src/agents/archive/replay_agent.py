import pandas as pd
import asyncio
from datetime import datetime
from src.core.bus import MessageBus
from src.core.agent import BaseAgent

class SovereignReplay(BaseAgent):
    """
    وكيل إعادة العرض السيادي (Sovereign Replay Agent).
    المسؤول عن طيّ الزمان عبر ضخ البيانات التاريخية في عروق النظام.
    """
    def __init__(self, name: str, bus: MessageBus, parquet_path: str):
        super().__init__(name, bus)
        self.parquet_path = parquet_path
        self.df = None
        self.is_running = False

    async def setup(self):
        # لم نعد نحمل الـ DataFrame كاملاً هنا لتوفير الرام
        self.logger.info(f"🎞️ آلة الزمن جاهزة للضخ المجدول من {self.parquet_path}")

    async def start_warp(self, start_idx: int = 0, limit: int = 43200, speed: float = 0.5):
        """
        البدء في طيّ الزمان عبر الضخ المجدول (Streaming).
        :param start_idx: نقطة البداية.
        :param limit: عدد الشموع (43200 دقيقة = شهر واحد تقريباً).
        :param speed: السرعة.
        """
        self.is_running = True
        self.logger.warning(f"🌀 بدأت المهمة: طيّ الزمان (ضخ مجدول) من النقطة {start_idx}...")

        chunk_size = 5000 # حجم الدفعة الواحدة في الرام
        total_pushed = 0

        while total_pushed < limit and self.is_running:
            current_chunk_limit = min(chunk_size, limit - total_pushed)
            
            # قراءة البيانات المطلوبة فقط عبر التحميل الانتقائي
            try:
                # التحميل الكلي لمعاينة الفهرس قد يتسبب في RAM Spike، لذا سنستخدم آلية الـ preview للبيانات الضرورية فقط
                # ملاحظة: Parquet لا يدعم iloc المباشر دون تحميل، لذا سنحمل الأعمدة المطلوبة لهذه الدفعة فقط
                full_df_preview = pd.read_parquet(self.parquet_path, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                df_chunk = full_df_preview.iloc[start_idx + total_pushed : start_idx + total_pushed + current_chunk_limit]
                del full_df_preview
            except Exception as e:
                self.logger.error(f"❌ خطأ في قراءة الدفعة: {e}")
                break

            for _, row in df_chunk.iterrows():
                if not self.is_running: break

                ts = row['timestamp']
                # تصحيح ذكي للزمن التاريخي: إذا كان رقماً، نحوله لطابع زمني
                if isinstance(ts, (int, float)):
                    dt = pd.to_datetime(ts, unit='ms' if ts > 1e11 else 's')
                else:
                    dt = pd.to_datetime(ts)
                
                full_date_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                time_str = dt.strftime("%H:%M")

                # 1. بث مزامنة الزمن السيادي
                await self.emit("chronos.set_sim_time", {"time": time_str, "full_date": full_date_str}, priority=0)

                # 2. بث بيانات السوق (OHLCV)
                price = float(row['close'])
                payload = {
                    "symbol": "BTC/USDT",
                    "timestamp": full_date_str,
                    "open": float(row['open']),
                    "high": float(row['high']),
                    "low": float(row['low']),
                    "close": price,
                    "volume": float(row['volume'])
                }
                
                await self.emit("market.ohlcv", payload)
                await self.emit("market.price_update", {"price": price, "timestamp": full_date_str})

                await asyncio.sleep(speed)
                total_pushed += 1

            # تنظيف الرام بعد كل دفعة
            del df_chunk
            import gc
            gc.collect()

        self.logger.info(f"🎬 اكتملت المهمة: تم ضخ {total_pushed} شمعة بنجاح.")
        self.is_running = False

    def stop_warp(self):
        self.is_running = False
