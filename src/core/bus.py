import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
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
        """بدء معالجة الأحداث في خلفية النظام."""
        self._running = True
        while self._running:
            priority, event = await self._queue.get()
            await self._dispatch(event)
            self._queue.task_done()

    async def stop(self) -> None:
        """إيقاف الناقل بسلام."""
        self._running = False
        logger.info("إيقاف ناقل الرسائل المركزي.")

    async def _dispatch(self, event: ArenaEvent) -> None:
        """توزيع الحدث على جميع المشتركين بصورة غير متزامنة (Fire-and-Forget)."""
        if event.topic in self._subscribers:
            for callback in self._subscribers[event.topic]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        # إطلاق المهمة في الخلفية دون انتظارها
                        # هذا يمنع المشترك البطيء من تعطيل الناقل
                        asyncio.create_task(callback(event))
                    else:
                        # تشغيل الدوال العادية في خيط منفصل
                        loop = asyncio.get_event_loop()
                        asyncio.create_task(loop.run_in_executor(None, callback, event))
                except Exception as e:
                    logger.error(f"فشل إرسال الحدث {event.topic} إلى {callback.__name__}: {e}")
