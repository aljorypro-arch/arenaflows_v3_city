"""
تحديث SovereignReplay للتكامل مع DataVault
"""
import pandas as pd
from typing import Optional
from datetime import datetime, timedelta
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
from src.data.data_vault import DataVault
import asyncio
import logging

logger = logging.getLogger("ArenaFlows.Agent.SovereignReplay")


class SovereignReplay(BaseAgent):
    """
    وكيل إعادة البث التاريخي المحدث
    يستخدم DataVault للوصول للبيانات التاريخية
    """
    
    def __init__(
        self, 
        name: str, 
        bus: MessageBus,
        symbol: str = "BTCUSDT",
        timeframe: str = "1m",
        data_vault: Optional[DataVault] = None
    ):
        super().__init__(name, bus)
        self.symbol = symbol
        self.timeframe = timeframe
        self.vault = data_vault or DataVault()
        self.data: Optional[pd.DataFrame] = None
        self.current_index = 0
        
    async def setup(self):
        """تهيئة الوكيل وتحميل البيانات"""
        self.logger.info(f"🎬 تهيئة وكيل إعادة البث: {self.symbol} @ {self.timeframe}")
        
        try:
            # تحميل البيانات من الخزينة
            self.data = self.vault.get_data(self.symbol, self.timeframe)
            
            self.logger.info(f"✅ تم تحميل {len(self.data)} شمعة")
            self.logger.info(f"📅 الفترة: {self.data.index.min()} إلى {self.data.index.max()}")
            
        except Exception as e:
            self.logger.error(f"❌ فشل تحميل البيانات: {e}")
            raise
    
    async def start_warp(
        self, 
        speed: int = 100,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        max_candles: Optional[int] = None
    ):
        """
        بدء السفر الزمني (Time Warp)
        
        Args:
            speed: سرعة البث (عدد الشموع في الثانية)
            start_date: تاريخ البداية (اختياري)
            end_date: تاريخ النهاية (اختياري)
            max_candles: الحد الأقصى لعدد الشموع (اختياري)
        """
        if self.data is None:
            raise RuntimeError("❌ لم يتم تحميل البيانات. قم باستدعاء setup() أولاً")
        
        # تصفية البيانات حسب التاريخ
        data = self.data.copy()
        if start_date:
            data = data[data.index >= start_date]
        if end_date:
            data = data[data.index <= end_date]
        if max_candles:
            data = data.head(max_candles)
        
        total_candles = len(data)
        self.logger.info(f"⏳ بدء طي الزمان: {total_candles} شمعة بسرعة {speed}x")
        
        delay = 1.0 / speed  # التأخير بين كل شمعة
        
        for idx, (timestamp, row) in enumerate(data.iterrows()):
            # بث حدث الوقت
            await self.bus.publish(
                topic="chronos.set_sim_time",
                payload={
                    "timestamp": timestamp.isoformat(),
                    "full_date": timestamp.strftime("%Y-%m-%d %H:%M:%S")
                },
                sender=self.name,
                priority=10
            )
            
            # بث بيانات السوق
            await self.bus.publish(
                topic="market.ohlcv",
                payload={
                    "symbol": self.symbol,
                    "timeframe": self.timeframe,
                    "timestamp": timestamp.isoformat(),
                    "open": float(row['open']),
                    "high": float(row['high']),
                    "low": float(row['low']),
                    "close": float(row['close']),
                    "volume": float(row['volume'])
                },
                sender=self.name,
                priority=5
            )
            
            # تقرير التقدم كل 10%
            if (idx + 1) % max(1, total_candles // 10) == 0:
                progress = ((idx + 1) / total_candles) * 100
                self.logger.info(f"⏳ التقدم: {progress:.1f}% ({idx + 1}/{total_candles})")
            
            await asyncio.sleep(delay)
        
        self.logger.info(f"✅ اكتمل طي الزمان: {total_candles} شمعة")
    
    async def run(self):
        """تشغيل الوكيل"""
        await self.setup()
        # لا نبدأ البث تلقائياً، ننتظر استدعاء start_warp()
