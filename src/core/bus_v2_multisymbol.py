import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json
from collections import defaultdict
from src.core.iron_dome import IronDome
from src.core.anti_spaghetti_guard import activate_guard

# Activate protection immediately
activate_guard()

logger = logging.getLogger("ArenaFlows.Core.Bus")

@dataclass(order=True)
class ArenaEvent:
    """تمثيل الحدث داخل نظام ArenaFlows."""
    priority: int = field(compare=True)
    topic: str = field(compare=False)
    payload: Any = field(compare=False)
    sender: str = field(compare=False)
    timestamp: datetime = field(default_factory=datetime.now, compare=True)

class MultiSymbolMessageBus:
    """
    🚀 ناقل الرسائل متعدد العملات (Multi-Symbol Diamond Bus)
    
    التحسينات:
    - قائمة منفصلة لكل عملة (لا ازدحام)
    - معالجة متوازية (async concurrent)
    - مراقبة الأداء (queue size monitoring)
    - دعم 20+ عملة بدون تأخير
    """
    def __init__(self, max_queue_size: int = 1000, max_symbols: int = 50) -> None:
        # قوائم منفصلة حسب الرمز
        self._symbol_queues: Dict[str, asyncio.Queue] = {}
        self._subscribers: Dict[str, List[Callable]] = {}
        
        # قائمة عامة للأحداث غير المرتبطة بعملة
        self._general_queue: asyncio.Queue = asyncio.Queue(maxsize=max_queue_size)
        
        # إعدادات
        self._max_queue_size = max_queue_size
        self._max_symbols = max_symbols
        self._running: bool = False
        
        # IPC للـ CLI
        self._ipc_server: Optional[asyncio.Server] = None
        self._ipc_clients: List[asyncio.StreamWriter] = []
        self._ipc_port = 9999
        
        # مراقبة الأداء
        self._event_counter = defaultdict(int)
        self._last_performance_report = datetime.now()
        
        logger.info("🚀 تم تشغيل ناقل الرسائل متعدد العملات (Multi-Symbol Diamond Bus)")

    def subscribe(self, topic: str, callback: Callable) -> None:
        """الاشتراك في موضوع معين."""
        if topic not in self._subscribers:
            self._subscribers[topic] = []
        self._subscribers[topic].append(callback)
        logger.debug(f"مشترك جديد في {topic} -> {callback.__name__}")

    def _extract_symbol(self, topic: str, payload: Any) -> Optional[str]:
        """استخراج رمز العملة من الموضوع أو البيانات."""
        # محاولة 1: من الموضوع مباشرة
        if '.' in topic:
            parts = topic.split('.')
            for part in parts:
                if 'USDT' in part or 'BTC' in part:
                    return part
        
        # محاولة 2: من البيانات
        if isinstance(payload, dict):
            if 'symbol' in payload:
                return payload['symbol']
            if 'pair' in payload:
                return payload['pair']
        
        return None

    async def publish(self, topic: str, payload: Any, sender: str, priority: int = 1) -> None:
        """نشر حدث - يوجه تلقائياً للقائمة المناسبة."""
        
        # Iron Dome Check
        if not IronDome.authorize(topic, payload):
            return

        event = ArenaEvent(priority=priority, topic=topic, payload=payload, sender=sender)
        
        # استخراج العملة
        symbol = self._extract_symbol(topic, payload)
        
        if symbol:
            # توجيه لقائمة العملة المخصصة
            if symbol not in self._symbol_queues:
                if len(self._symbol_queues) >= self._max_symbols:
                    logger.warning(f"⚠️ وصلنا للحد الأقصى من العملات ({self._max_symbols})")
                    # استخدم القائمة العامة
                    await self._general_queue.put((priority, event))
                else:
                    # أنشئ قائمة جديدة للعملة
                    self._symbol_queues[symbol] = asyncio.Queue(maxsize=self._max_queue_size)
                    # شغّل معالج خاص بها
                    asyncio.create_task(self._process_symbol_queue(symbol))
                    logger.info(f"✅ تم إنشاء قائمة جديدة للعملة: {symbol}")
            
            # أضف للقائمة المخصصة
            try:
                await asyncio.wait_for(
                    self._symbol_queues[symbol].put((priority, event)),
                    timeout=1.0
                )
                self._event_counter[symbol] += 1
            except asyncio.TimeoutError:
                logger.error(f"🔴 قائمة {symbol} ممتلئة! حجم القائمة: {self._symbol_queues[symbol].qsize()}")
        else:
            # أحداث عامة (غير مرتبطة بعملة)
            await self._general_queue.put((priority, event))
            self._event_counter['_general'] += 1
        
        logger.debug(f"📨 حدث جديد: [{topic}] من [{sender}] -> {symbol or 'General'}")

    async def _process_symbol_queue(self, symbol: str):
        """معالجة قائمة عملة محددة (يعمل بالتوازي مع العملات الأخرى)."""
        logger.info(f"🏁 بدء معالج العملة: {symbol}")
        queue = self._symbol_queues[symbol]
        
        while self._running:
            try:
                # انتظر حدث جديد (مع timeout لتفقد حالة التشغيل)
                priority, event = await asyncio.wait_for(queue.get(), timeout=1.0)
                
                # معالجة متوازية (لا تنتظر)
                asyncio.create_task(self._dispatch(event))
                queue.task_done()
                
            except asyncio.TimeoutError:
                # لا توجد أحداث - استمر في الحلقة
                continue
            except Exception as e:
                logger.error(f"⚠️ خطأ في معالج {symbol}: {e}")
        
        logger.info(f"🛑 توقف معالج العملة: {symbol}")

    async def _process_general_queue(self):
        """معالجة القائمة العامة."""
        logger.info("🏁 بدء المعالج العام")
        
        while self._running:
            try:
                priority, event = await asyncio.wait_for(self._general_queue.get(), timeout=1.0)
                asyncio.create_task(self._dispatch(event))
                self._general_queue.task_done()
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"⚠️ خطأ في المعالج العام: {e}")
        
        logger.info("🛑 توقف المعالج العام")

    async def start(self) -> None:
        """بدء معالجة الأحداث."""
        self._running = True
        
        # تشغيل خادم IPC مع معالجة Port already in use
        ipc_started = False
        for port_offset in range(10):  # محاولة 10 ports
            try:
                test_port = self._ipc_port + port_offset
                self._ipc_server = await asyncio.start_server(self._handle_ipc, '127.0.0.1', test_port)
                asyncio.create_task(self._ipc_server.serve_forever())
                logger.info(f"🚀 خادم النبض (IPC) متاح على المنفذ {test_port}")
                ipc_started = True
                break
            except OSError as e:
                if e.errno == 10048:  # Port already in use
                    logger.debug(f"⚪ المنفذ {test_port} مشغول، جاري المحاولة على منفذ آخر...")
                    continue
                else:
                    logger.error(f"❌ خطأ في تشغيل IPC: {e}", exc_info=True)
                    break
        
        if not ipc_started:
            logger.warning("⚠️ لم يتم تشغيل IPC server (جميع المنافذ مشغولة أو خطأ)")
        
        # تشغيل المعالج العام
        asyncio.create_task(self._process_general_queue())
        
        # تشغيل مراقب الأداء
        asyncio.create_task(self._performance_monitor())
        
        logger.info("✅ ناقل الرسائل متعدد العملات جاهز!")

    async def _performance_monitor(self):
        """مراقبة أداء القوائم وإصدار تنبيهات."""
        while self._running:
            await asyncio.sleep(60)  # كل دقيقة
            
            # تقرير الأداء
            total_events = sum(self._event_counter.values())
            
            if total_events > 0:
                logger.info(f"📊 تقرير الأداء (آخر دقيقة):")
                logger.info(f"   إجمالي الأحداث: {total_events}")
                logger.info(f"   العملات النشطة: {len(self._symbol_queues)}")
                
                # تفاصيل كل عملة
                for symbol, count in sorted(self._event_counter.items(), key=lambda x: x[1], reverse=True):
                    if symbol == '_general':
                        continue
                    if symbol in self._symbol_queues:
                        queue_size = self._symbol_queues[symbol].qsize()
                        logger.info(f"   {symbol}: {count} أحداث | حجم القائمة: {queue_size}")
                        
                        # تنبيه إذا القائمة ممتلئة 50%+
                        if queue_size > self._max_queue_size * 0.5:
                            logger.warning(f"⚠️ تحذير: قائمة {symbol} ممتلئة {queue_size}/{self._max_queue_size}")
            
            # إعادة ضبط العداد
            self._event_counter.clear()

    async def _handle_ipc(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """التعامل مع اتصال CLI - قراءة الأوامر وبث البيانات."""
        addr = writer.get_extra_info('peername')
        logger.info(f"📟 التحام CLI جديد: {addr}")
        self._ipc_clients.append(writer)
        
        try:
            while self._running and not writer.transport.is_closing():
                # محاولة قراءة سطر من البيانات (تايم أوت سريع لتجنب التعليق)
                try:
                    data = await asyncio.wait_for(reader.readline(), timeout=1.0)
                    if not data:
                        break
                    
                    # تحويل البيانات المستلمة لحدث ونشره داخلياً
                    try:
                        event_dict = json.loads(data.decode())
                        topic = event_dict.get("topic")
                        payload = event_dict.get("payload", {})
                        sender = event_dict.get("sender", "External_IPC")
                        
                        if topic:
                            # نشر الحدث في الناقل ليعالجه المحرك
                            asyncio.create_task(self.publish(topic, payload, sender))
                            
                    except json.JSONDecodeError:
                        logger.error(f"❌ خطأ في تنسيق JSON من {addr}")
                        
                except asyncio.TimeoutError:
                    # لا توجد بيانات حالياً، استمر في الحلقة
                    continue
                except ConnectionResetError:
                    break
                    
        except Exception as e:
            logger.error(f"⚠️ خطأ في معالج IPC لـ {addr}: {e}")
        finally:
            if writer in self._ipc_clients:
                self._ipc_clients.remove(writer)
            writer.close()
            try:
                await writer.wait_closed()
            except:
                pass
            logger.info(f"🔌 انفصال CLI: {addr}")

    async def stop(self) -> None:
        """إيقاف الناقل."""
        self._running = False
        if self._ipc_server:
            self._ipc_server.close()
            await self._ipc_server.wait_closed()
        logger.info("إيقاف ناقل الرسائل متعدد العملات")

    async def _dispatch(self, event: ArenaEvent) -> None:
        """توزيع الحدث على المشتركين."""
        # 1. إرسال للمشتركين المحليين
        if event.topic in self._subscribers:
            for callback in self._subscribers[event.topic]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        asyncio.create_task(callback(event))
                    else:
                        loop = asyncio.get_event_loop()
                        loop.run_in_executor(None, callback, event)
                except Exception as e:
                    logger.error(f"فشل إرسال الحدث {event.topic}: {e}")

        # 2. بث النبض لعمليات CLI
        if self._ipc_clients:
            try:
                event_data = {
                    "topic": event.topic,
                    "payload": event.payload,
                    "sender": event.sender,
                    "timestamp": event.timestamp.isoformat()
                }
                
                def sovereign_json_handler(obj):
                    if hasattr(obj, 'isoformat'):
                        return obj.isoformat()
                    return str(obj)

                message_bytes = (json.dumps(event_data, default=sovereign_json_handler) + "\n").encode()
                
                async def fire_and_forget_ipc(msg_bytes):
                    dead_clients = []
                    for writer in self._ipc_clients:
                        try:
                            if writer.transport and not writer.transport.is_closing():
                                writer.write(msg_bytes)
                            else:
                                dead_clients.append(writer)
                        except (RuntimeError, ConnectionError, BrokenPipeError, Exception):
                            dead_clients.append(writer)
                    
                    for dead in dead_clients:
                        if dead in self._ipc_clients:
                            try:
                                self._ipc_clients.remove(dead)
                            except: pass

                asyncio.create_task(fire_and_forget_ipc(message_bytes))
                        
            except Exception as e:
                logger.error(f"⚠️ فشل بث النبض: {e}")

# الاسم المستعار للتوافق
MessageBus = MultiSymbolMessageBus
