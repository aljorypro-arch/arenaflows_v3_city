import asyncio
import logging
from src.core.agent import BaseAgent
from src.core.bus import ArenaEvent
from src.core.web_server import broadcast_event

logger = logging.getLogger("ArenaFlows.Agent.CanvasBridge")

class CanvasBridgeAgent(BaseAgent):
    """
    جسر الساحة (Canvas Bridge Agent).
    يستمع لكافة الأحداث المهمة في النظام ويرسلها فوراً لسيرفر الويب عبر WebSocket.
    """
    async def setup(self):
        # الاشتراك في مواضيع تهم الواجهة البصرية
        topics = [
            "market.ohlcv", 
            "court.intent", 
            "court.verdict", 
            "court.loyalty_update",
            "exchange.order_filled", 
            "exchange.balance_update"
        ]
        
        for topic in topics:
            self.subscribe(topic, self.on_event_received)
            
        self.logger.info("📡 جسر الساحة نشط ويرصد قنوات الحقيقة.")

    async def on_event_received(self, event: ArenaEvent):
        """تحويل حدث النظام إلى رسالة بث للسيرفر."""
        payload = {
            "topic": event.topic,
            "sender": event.sender,
            "payload": event.payload,
            "timestamp": getattr(event, 'timestamp', None)
        }
        
        # إرسال الحدث إلى مدير الـ WebSocket (يتم في الخلفية)
        asyncio.create_task(broadcast_event(payload))
