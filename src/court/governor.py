import logging
import asyncio
from typing import Dict, Optional
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

logger = logging.getLogger("ArenaFlows.Court.Governor")

class SovereignGovernor(BaseAgent):
    """
    الحاكم السيادي (Sovereign Governor).
    المسؤول عن إنفاذ "السيادة المشروطة" وتعديل أوزان القضاة ديناميكياً.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.regime = "NORMAL"
        self.default_weights = {
            "WaveJudge": 0.5,
            "Oracle": 0.3,
            "ContextProvost": 0.2
        }
        self.current_weights = self.default_weights.copy()
        self.liquidity_expiry_task = None

    async def setup(self):
        self.logger.info("الحاكم السيادي (Governor) في مركز القيادة.. نراقب الدستور.")
        # الحاكم لم يعد يعتمد على إشارات الأوراكل المباشرة لتغيير الأوزان
        # بل يعتمد على حالة السوق العامة الموثقة في Mizan
        # self.subscribe("oracle.signal", self.on_market_shock)
        # الاستماع لطلبات المحكمة للحصول على الأوزان الحالية
        self.subscribe("court.request_weights", self.on_weight_request)

    async def on_market_shock(self, event: ArenaEvent):
        """تفعيل سيادة الحيتان عند رصد صدمة في السيولة/السعر."""
        payload = event.payload
        if payload.get("type") in ["CRT_STRIKE_LONG", "CRT_STRIKE_SHORT"]:
            self.logger.warning(f"🚨 صدمة سيولة مكتشفة! تفعيل سيادة WhaleHunter.")
            await self._activate_liquidity_regime()

    async def _activate_liquidity_regime(self):
        """إنفاذ وضع السيادة المشروطة."""
        self.regime = "LIQUIDITY_DOMINANT"
        
        # تعديل الأوزان: القضاة الأساسيون يقتسمون القوة المطلقة عند الصدمات
        suggested_weights = {
            "WaveJudge": 0.5,
            "Oracle": 0.5
        }
        
        # إرسال الاقتراح للمنسق (أولوية قصوى)
        await self.emit("weights.suggest", {
            "source": "governor",
            "weights": suggested_weights,
            "confidence": 1.0,
            "reason": "Liquidity shock detected"
        })
        
        self.logger.warning("⚔️ السيادة المشروطة مفعلة الآن. القضاة الأساسيون يقودون المحكمة.")
        
        # إيقاف أي مهمة انتهاء سابقة
        if self.liquidity_expiry_task:
            self.liquidity_expiry_task.cancel()
            
        # جدولة العودة للوضع الطبيعي بعد 5 دقائق (أو حسب الحاجة)
        self.liquidity_expiry_task = asyncio.create_task(self._cooldown(300))

    async def _cooldown(self, seconds: int):
        await asyncio.sleep(seconds)
        self.regime = "NORMAL"
        
        # إرسال الأوزان الافتراضية للمنسق
        await self.emit("weights.suggest", {
            "source": "governor",
            "weights": self.default_weights.copy(),
            "confidence": 0.5,
            "reason": "Cooldown complete"
        })
        
        self.logger.info("♻️ هدوء العاصفة. العودة للأوزان الافتراضية والدستور العادي.")

    async def on_weight_request(self, event: ArenaEvent):
        """الرد على المحكمة بالأوزان السيادية اللحظية."""
        # لم يعد Governor يرد مباشرة، بل يترك الأمر للمنسق
        pass

    def get_current_weights(self) -> Dict[str, float]:
        return self.current_weights
