"""
وكيل Binance الحي (BinanceLiveAgent)
المسؤول عن الاتصال بـ Binance via WebSocket وتوفير البيانات الحية للنظام.
"""
import asyncio
import json
import logging
import websockets
import ssl
import httpx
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
    def __init__(self, name: str, version: str, bus: MessageBus, symbols: List[str] = None, intervals: List[str] = None):
        super().__init__(name, version, bus)
        self.symbols = symbols or ["btcusdt", "ethusdt"]
        self.intervals = intervals or ["1m"] # قائمة الفريمات المطلوبة
        self.base_url = "wss://stream.binance.com:9443/stream"
        self._running = False
        self._ws = None
        self._reconnect_delay = 5
        
        self._latest_candles: Dict[str, dict] = {}
        self._current_prices: Dict[str, float] = {}

    def get_current_prices(self) -> Dict[str, float]:
        """إرجاع أحدث الأسعار (للاستخدام المتزامن)."""
        return self._current_prices.copy()

    async def setup(self):
        self.logger.info(f"🔌 وكيل Binance الحي جاهز. الرموز: {self.symbols} | الفريمات: {self.intervals}")

    def _build_stream_url(self) -> str:
        """بناء رابط الاشتراك المجمع (Matrix Subscription)"""
        streams = []
        for s in self.symbols:
            for i in self.intervals:
                streams.append(f"{s.lower()}@kline_{i}")
        
        stream_str = "/".join(streams)
        return f"{self.base_url}?streams={stream_str}"

    async def run(self):
        """بدء حلقة الاتصال الرئيسية"""
        await self.setup()
        
        # 1. تحميل التاريخ (Backfill) لتفادي مشكلة البداية الباردة
        self.logger.info("⏳ جاري تحميل البيانات التاريخية لملء ذاكرة القضاة...")
        await self._fetch_and_broadcast_history()
        
        self._running = True
        
        while self._running:
            try:
                url = self._build_stream_url()
                self.logger.info(f"🌐 جاري الاتصال بـ Binance WebSocket...")
                
                # إعداد SSL context لضمان التوافق
                ssl_context = ssl.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE

                async with websockets.connect(
                    url, 
                    ssl=ssl_context,
                    ping_interval=20, 
                    ping_timeout=20,  
                    close_timeout=10,
                    open_timeout=30,  # MODIFIED: إطالة مهلة فتح الاتصال لتجنب الـ Timeout
                    max_size=None     
                ) as ws:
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

    async def _fetch_and_broadcast_history(self):
        """جلب آخر 350 شمعة من REST API وبثها للنظام (Parallel & Optimized)."""
        limit = 350
        tasks = []

        async with httpx.AsyncClient() as client:
            # 1. Execute sequentially to prevent network congestion/rate limiting
            for symbol in self.symbols:
                for interval in self.intervals:
                    url = f"https://api.binance.com/api/v3/klines?symbol={symbol.upper()}&interval={interval}&limit={limit}"
                    try:
                        await self._fetch_single_history(client, symbol, interval, url)
                        await asyncio.sleep(0.5) # تأخير بسيط لضمان الاستقرار
                    except Exception as e:
                        self.logger.error(f"❌ خطأ أثناء جلب تاريخ {symbol} {interval}: {e}")

    async def _fetch_single_history(self, client, symbol, interval, url):
        """Helper for parallel fetch."""
        try:
            resp = await client.get(url, timeout=20.0) # زيادة المهلة لضمان الجلب
            if resp.status_code == 200:
                klines = resp.json()
                self.logger.info(f"📥 تم جلب {len(klines)} شمعة تاريخية لـ {symbol} {interval}")
                
                # Optimization: Do NOT broadcast 500 events per symbol.
                # Instead, just update the internal state and let agents query it or send a single "HISTORY_LOADED" event.
                # BUT, since Judges rely on 'market.ohlcv' to build their buffer, we must send them.
                # We will send them, but we can do it faster or in a way that doesn't choke the bus.
                
                # Current approach: Publish all. 
                # To speed up, we don't await each publish individually in a blocking way if not needed.
                # The bus.publish is async, so we just fire them.
                
                for k in klines:
                    ts = datetime.fromtimestamp(k[0] / 1000.0)
                    candle_data = {
                        "symbol": symbol.upper(),
                        "timeframe": interval,
                        "timestamp": ts.isoformat(),
                        "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
                        "is_closed": True,
                        "is_history": True
                    }
                    self._current_prices[symbol.upper()] = candle_data['close']
                    # Use a lower priority for history to let heartbeat/status pass through
                    await self.bus.publish(topic="market.ohlcv", payload=candle_data, sender=self.name, priority=0)
                    
            else:
                self.logger.error(f"❌ فشل جلب التاريخ لـ {symbol}: {resp.status_code}")
        except Exception as e:
            self.logger.error(f"⚠️ تفشل جلب {symbol} {interval}: {e}")

    async def _handle_message(self, message: str):
        """معالجة الرسالة الواردة من WebSocket"""
        try:
            data = json.loads(message)
            if "data" not in data:
                return

            payload = data["data"]
            k = payload.get("k", {})
            if not k:
                return

            symbol = k.get("s")
            interval = k.get("i")
            is_closed = k.get("x")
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
            
            self._current_prices[symbol] = candle_data['close']

            # 1. بث توقيت النظام
            await self.bus.publish(
                topic="chronos.set_sim_time",
                payload={"timestamp": timestamp.isoformat(), "full_date": timestamp.strftime("%Y-%m-%d %H:%M:%S")},
                sender=self.name,
                priority=10
            )

            # 2. بث بيانات السوق
            await self.bus.publish(
                topic="market.ohlcv",
                payload=candle_data,
                sender=self.name,
                priority=5
            )

            if is_closed:
                self.logger.info(f"🕯️ إغلاق شمعة {symbol} {interval}: {candle_data['close']}")
            
        except Exception as e:
            self.logger.error(f"⚠️ خطأ في معالجة الرسالة: {e}")

    async def stop(self):
        self._running = False
        if self._ws:
            await self._ws.close()
