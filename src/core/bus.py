import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json
import os
from src.core.iron_dome import IronDome

# إعداد الـ Logger السيادي
logger = logging.getLogger("ArenaFlows.Core.Bus")

@dataclass(order=True)
class ArenaEvent:
    """تمثيل الحدث داخل نظام ArenaFlows."""
    priority: int = field(compare=True)
    topic: str = field(compare=False)
    payload: Any = field(compare=False)
    sender: str = field(compare=False)
    timestamp: datetime = field(default_factory=datetime.now, compare=True)

class MessageBus:
    """
    ناقل الرسائل المركزي (Diamond Core Bus).
    يعمل كمحرك للأحداث (Event Engine) يربط جميع الوكلاء.
    """
    def __init__(self) -> None:
        self._subscribers: Dict[str, List[Callable]] = {}
        self._queue: asyncio.PriorityQueue = asyncio.PriorityQueue()
        self._running: bool = False
        self._ipc_server: Optional[asyncio.Server] = None
        self._ipc_clients: List[asyncio.StreamWriter] = []
        self._ipc_port = 9999 # الميناء السيادي للنبض
        logger.info("تم تشغيل ناقل الرسائل المركزي (Diamond Bus) بنجاح.")

    def subscribe(self, topic: str, callback: Callable) -> None:
        """الاشتراك في موضوع معين (Topic)."""
        if topic not in self._subscribers:
            self._subscribers[topic] = []
        self._subscribers[topic].append(callback)
        logger.debug(f"مشترك جديد في الموضوع: {topic} -> {callback.__name__}")

    async def publish(self, topic: str, payload: Any, sender: str, priority: int = 1) -> None:
        """نشر حدث جديد في الناقل."""
        
        # 🛑 IRON DOME CHECK (نقطة التفتيش السيادية)
        if not IronDome.authorize(topic, payload):
            # تم اعتراض الرسالة وتدميرها
            return

        event = ArenaEvent(priority=priority, topic=topic, payload=payload, sender=sender)
        await self._queue.put((priority, event))
        logger.debug(f"حدث جديد: [{topic}] من [{sender}]")

    async def start(self) -> None:
        """بدء معالجة الأحداث وتشغيل خادم النبض (IPC)."""
        self._running = True
        # تشغيل خادم النبض للـ CLI
        self._ipc_server = await asyncio.start_server(self._handle_ipc, '127.0.0.1', self._ipc_port)
        asyncio.create_task(self._ipc_server.serve_forever())
        logger.info(f"🚀 خادم النبض (IPC) متاح الآن على المنفذ {self._ipc_port}")

        while self._running:
            priority, event = await self._queue.get()
            await self._dispatch(event)
            self._queue.task_done()

    async def _handle_ipc(self, reader, writer):
        """التعامل مع اتصال CLI جديد."""
        addr = writer.get_extra_info('peername')
        logger.info(f"📟 التحام CLI جديد: {addr}")
        self._ipc_clients.append(writer)
        try:
            # ننتظر حتى ينغلق الاتصال أو يتوقف النظام
            while self._running:
                if writer.transport.is_closing():
                    break
                await asyncio.sleep(2)
        except Exception:
            pass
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
        """إيقاف الناقل وخادم النبض."""
        self._running = False
        # 🛑 POISON PILL: إيقاظ الحلقة الرئيسية لتنتهي
        stop_event = ArenaEvent(priority=0, topic="SYSTEM.STOP", payload={}, sender="SYSTEM")
        await self._queue.put((0, stop_event))
        
        if self._ipc_server:
            self._ipc_server.close()
            await self._ipc_server.wait_closed()
        logger.info("إيقاف ناقل الرسائل المركزي وخادم النبض.")

    async def _dispatch(self, event: ArenaEvent) -> None:
        """توزيع الحدث على المشتركين وبثه عبر النبض (IPC)."""
        # 1. إرسال للمشتركين المحليين
        if event.topic in self._subscribers:
            for callback in self._subscribers[event.topic]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        asyncio.create_task(callback(event))
                    else:
                        loop = asyncio.get_event_loop()
                        asyncio.create_task(loop.run_in_executor(None, callback, event))
                except Exception as e:
                    logger.error(f"فشل إرسال الحدث {event.topic}: {e}")

        # 2. بث النبض لعمليات الـ CLI الخارجية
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
                
                # إرسال سريع وغير معطل
                async def fire_and_forget_ipc(msg_bytes):
                    dead_clients = []
                    for writer in self._ipc_clients:
                        try:
                            # 🛡️ تحقق فائق الصرامة قبل الإرسال لتجنب تحذيرات asyncio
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
                logger.error(f"⚠️ فشل بث النبض (IPC JSON Error): {e}")
