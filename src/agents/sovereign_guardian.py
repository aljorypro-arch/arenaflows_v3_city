"""
🛡️ Sovereign Guardian (الحارس السيادي)
وكيل مختص يتولى إدارة وحماية المراكز بعد تسلمها من القضاة.
النسخة البدائية: تنفيذ خروج فوري وشامل (EXIT) فور استلام الإشارة.
"""
import logging
from typing import Dict, Any
from src.core.agent import BaseAgent
from src.core.bus import ArenaEvent

logger = logging.getLogger("ArenaFlows.Agents.SovereignGuardian")

class SovereignGuardian(BaseAgent):
    """
    أهل الاختصاص: الحارس الذي لا ينام عند القمم.
    يتلقى "إشارة التسليم" ويتحمل المسؤولية الكاملة عن الإغلاق.
    """
    
    def __init__(self, name: str, bus: Any) -> None:
        super().__init__(name, bus)
        # الاشتراك في موضوع "تسليم الأمانة"
        self.subscribe("position.handover", self.on_handover_received)
        logger.info(f"🏛️ تم تدشين الحارس السيادي [{name}] وهو في حالة تأهب لاستلام الأمانة.")

    async def on_handover_received(self, event: ArenaEvent) -> None:
        """
        بروتوكول استلام وتسوية الأمانة.
        بمجرد وصول الرسالة، يتم إبرام تنفيذ الخروج الفوري.
        """
        payload = event.payload
        symbol = payload.get("symbol", "BTCUSDT")
        judge = payload.get("judge", "Unknown")
        reason = payload.get("reason", "HANDOVER")
        
        logger.warning(f"🚨 [HANDOVER] استلام أمانة من القاضي [{judge}] لرمز [{symbol}] | السبب: {reason}")
        
        # صياغة أمر الخروج السيادي (EXIT)
        # ملاحظة: المحاكي يفهم "EXIT" كإغلاق كامل للمركز الحالي
        order_payload = {
            "symbol": symbol,
            "side": "EXIT",
            "type": "MARKET",
            "amount": 0.0, # الكمية 0 تعني إغلاق الكل في منطق المحاكي الموحد
            "comment": f"SovereignGuardian Execution: Controlled Exit after {judge} handover"
        }
        
        # ⚡ تنفيذ المطرقة: إرسال أمر الإغلاق فوراً لناقل الأوامر
        logger.info(f"🔥 [EXECUTION] الحارس السيادي يغلق المركز الآن لرمز [{symbol}]...")
        await self.emit("trade.execute_order", order_payload, priority=0) # أولوية قصوى
        
        logger.info(f"✅ [COMPLETED] تم إخلاء المسؤولية وإغلاق المركز بنجاح. القاضي [{judge}] مبرأ الذمة الآن.")

if __name__ == "__main__":
    # للاختبار المستقبلي أو التشغيل المنفصل
    pass
