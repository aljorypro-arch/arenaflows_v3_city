import logging
import asyncio
from typing import Dict, Optional
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
from src.court.karma_ledger import KarmaLedger

logger = logging.getLogger("ArenaFlows.Court.Governor")

class SovereignGovernor(BaseAgent):
    """
    الحاكم السيادي (Sovereign Governor).
    المسؤول عن إنفاذ "السيادة المشروطة" وتعديل أوزان القضاة ديناميكياً.
    يعتمد الآن على سجل الكارما (KarmaLedger) كمصدر للحقيقة.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.regime = "NORMAL"
        self.karma = KarmaLedger() # Book of Deeds
        self.liquidity_expiry_task = None
        self.current_prices: Dict[str, float] = {}
        self.audit_task = None

    async def setup(self):
        self.logger.info("الحاكم السيادي (Governor) في مركز القيادة.. نراقب الدستور وسجل الكارما.")
        # متابعة طلبات المحكمة
        self.subscribe("court.request_weights", self.on_weight_request)
        # متابعة السوق لتحديث الأسعار للمحاسبة
        self.subscribe("market.ohlcv", self.on_market_update)
        
        # بدء حلقة المحاسبة المستمرة
        self.audit_task = asyncio.create_task(self.audit_loop())

    async def on_market_update(self, event: ArenaEvent):
        """تحديث الأسعار الحالية للمحاسبة."""
        payload = event.payload
        symbol = payload.get("symbol")
        close_price = payload.get("close")
        if symbol and close_price:
            self.current_prices[symbol] = close_price

    async def audit_loop(self):
        """حلقة التدقيق والمحاسبة الدورية (The Auditor Loop)."""
        self.logger.info("🕵️ بدء دوريات المحقق الآلي (Karma Auditor)...")
        while True:
            try:
                # تدقيق كل دقيقة
                await asyncio.sleep(60)
                
                if self.current_prices:
                    # تمرير الأسعار الحالية لسجل الكارما لمحاسبة الصفقات المعلقة
                    await self.karma.audit_pending_votes(self.current_prices)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"⚠️ خطأ في دورية المحاسبة: {e}")
                await asyncio.sleep(60)

    async def on_market_shock(self, event: ArenaEvent):
        """تفعيل سيادة الحيتان عند رصد صدمة في السيولة/السعر."""
        # مبدئياً نعطل هذا الجزء لعدم تعارضه مع الكارما، أو نعيد صياغته لاحقاً
        pass

    async def on_weight_request(self, event: ArenaEvent):
        """الرد على المحكمة بالأوزان السيادية اللحظية من سجل الكارما."""
        payload = event.payload
        case_id = payload.get("case_id")
        
        # جلب الأوزان الحية من السجل (تشمل العقوبات والحظر)
        live_weights = {}
        # ن iterating over known judges in the ledger
        for judge_name in self.karma.judges_weights.keys():
            live_weights[judge_name] = await self.karma.get_judge_weight(judge_name)
            
        # إرسال الأوزان للمحكمة
        await self.emit("court.provide_weights", {
            "case_id": case_id,
            "weights": live_weights,
            "regime": self.regime
        })
        self.logger.debug(f"⚖️ تم تزويد المحكمة بأوزان الكارما للقضية {case_id}")

    def get_current_weights(self) -> Dict[str, float]:
        # This might be deprecated or need to be async
        return self.karma.judges_weights

