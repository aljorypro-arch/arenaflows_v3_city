"""
وكيل Binance الحي (BinanceLiveAgent)
المسؤول عن الاتصال بـ Binance via WebSocket وتوفير البيانات الحية للنظام.
"""
import asyncio
import json
import logging
import websockets
import ssl
from datetime import datetime
from typing import Dict, List, Optional
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

logger = logging.getLogger("ArenaFlows.Agent.BinanceLive")

class BinanceLiveAgent(BaseAgent):
    """
    وكيل الاتصال الحي بـ Binance.
    - يتصل بـ Websocket
    - يبث أحداث market.ohlcv و chronos.set_sim_time في الوقت الفعلي
    """
    def __init__(self, name: str, bus: MessageBus, symbols: List[str] = None, intervals: List[str] = None):
        super().__init__(name, bus)
        self.symbols = symbols or ["btcusdt", "ethusdt"]
        self.intervals = intervals or ["1m"] # قائمة الفريمات المطلوبة
        self.base_url = "wss://stream.binance.com:9443/stream"
        self._running = False
        self._ws = None
        self._reconnect_delay = 5
        
        # مخزن مؤقت لآخر شمعة لكل رمز لتجنب تكرار البيانات غير الضرورية
        self._latest_candles: Dict[str, dict] = {}

    async def setup(self):
        self.logger.info(f"🔌 وكيل Binance الحي جاهز. الرموز: {self.symbols} | الفريمات: {self.intervals}")

    def _build_stream_url(self) -> str:
        """بناء رابط الاشتراك المجمع (Matrix Subscription)"""
        streams = []
        for s in self.symbols:
            for i in self.intervals:
                # نشترك في كل رمز مع كل فريم مطلوب
                streams.append(f"{s.lower()}@kline_{i}")
        
        stream_str = "/".join(streams)
        return f"{self.base_url}?streams={stream_str}"

    async def run(self):
        """بدء حلقة الاتصال الرئيسية"""
        await self.setup()
        self._running = True
        
        while self._running:
            try:
                url = self._build_stream_url()
                self.logger.info(f"🌐 جاري الاتصال بـ Binance WebSocket...")
                
                # إعداد SSL context لضمان التوافق
                ssl_context = ssl.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE

                async with websockets.connect(url, ssl=ssl_context) as ws:
                    self._ws = ws
                    self.logger.info("✅ تم الاتصال بنجاح! بدء استقبال البيانات...")
                    
                    async for message in ws:
                        if not self._running:
                            break
                        
                        await self._handle_message(message)

            except Exception as e:
                self.logger.error(f"❌ خطأ في الاتصال: {e}")
                self.logger.info(f"🔄 إعادة المحاولة خلال {self._reconnect_delay} ثوانٍ...")
                await asyncio.sleep(self._reconnect_delay)

    async def _handle_message(self, message: str):
        """معالجة الرسالة الواردة من WebSocket"""
        try:
            data = json.loads(message)
            
            # التحقق من نوع الرسالة
            if "data" not in data:
                return

            payload = data["data"]
            k = payload.get("k", {})
            
            # نتأكد أن لدينا بيانات شمعة
            if not k:
                return

            symbol = k.get("s")  # Symbol eg BTCUSDT
            interval = k.get("i") # Interval eg 1m
            is_closed = k.get("x") # Is candle closed?
            
            # استخراج البيانات
            ts_ms = k.get("t")
            timestamp = datetime.fromtimestamp(ts_ms / 1000.0)
            
            candle_data = {
                "symbol": symbol,
                "timeframe": interval,
                "timestamp": timestamp.isoformat(),
                "open": float(k.get("o")),
                "high": float(k.get("h")),
                "low": float(k.get("l")),
                "close": float(k.get("c")),
                "volume": float(k.get("v")),
                "is_closed": is_closed
            }

            # 1. بث توقيت النظام (مزامنة مع السوق)
            # نقوم بذلك مع كل تحديث، أو يمكن تقليله ليكون مرة في الثانية إذا لزم الأمر
            # هنا سنبثه مع كل شمعة مغلقة أو تحديث سعري
            await self.bus.publish(
                topic="chronos.set_sim_time",
                payload={
                    "timestamp": timestamp.isoformat(),
                    "full_date": timestamp.strftime("%Y-%m-%d %H:%M:%S")
                },
                sender=self.name,
                priority=10
            )

            # 2. بث بيانات السوق (OHLCV)
            # نبث البيانات دائماً (لتحديث السعر الحالي)
            await self.bus.publish(
                topic="market.ohlcv",
                payload=candle_data,
                sender=self.name,
                priority=5
            )

            # للتنقيح: طباعة شمعة مغلقة فقط
            if is_closed:
                self.logger.info(f"🕯️ إغلاق شمعة {symbol} {interval}: {candle_data['close']}")
            
        except Exception as e:
            self.logger.error(f"⚠️ خطأ في معالجة الرسالة: {e}")

    async def stop(self):
        self._running = False
        if self._ws:
            await self._ws.close()
