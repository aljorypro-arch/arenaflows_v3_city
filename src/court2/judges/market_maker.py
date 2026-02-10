# src/court2/judges/market_maker.py
from .base import Judge
from ..types import JudgeVote, MarketVector
import time
import numpy as np

class Judge_MarketMaker(Judge):
    """
    قاضي صانع السوق (Market Maker Judge)
    يقوم بتحليل تدفق السيولة واكتشاف المصائد السعرية.

    Attributes:
        weight (float): وزن القاضي في التصويت.
    """
    def __init__(self, weight: float = 3.5):
        self.id = "Judge_MarketMaker"
        self.name = self.id
        self.weight = weight

    async def vote(self, market: MarketVector) -> JudgeVote:
        """
        تحليل بيانات السوق وإصدار التصويت بناءً على السيولة.

        Args:
            market (MarketVector): كائن ناقل السوق الذي يحتوي على بيانات السيولة والـ VWAP.

        Returns:
            JudgeVote: كائن التصويت الذي يحتوي على القرار، الثقة، والتعليل.
        """

        vwap_dist = getattr(market, "vwap_distance", 0.0)
        volume_spike = getattr(market, "volume_spike", 0.0)
        liquidity_sweep = getattr(market, "liquidity_sweep", False)

        # منطق المصيدة (Trap Detection)
        # إذا كان السعر بعيداً عن VWAP مع زخم عالٍ وسحب سيولة، فهذا فخ
        trap = (
            abs(vwap_dist) > 2.0 and
            volume_spike > 1.5 and
            liquidity_sweep
        )

        # تقدير بيئة السيولة
        if trap:
            decision = "WAIT"
            confidence = 0.85
            justification = "LIQUIDITY_SHOCK (TRAP_DETECTED)"
        else:
            # سيولة طبيعية → لا مانع من الدخول مع الاتجاه العام
            # ملاحظة: القرار BUY هنا سيتوازن مع قضاة الاتجاه الآخرين
            decision = "BUY"  
            confidence = 0.65
            justification = "NORMAL_LIQUIDITY"

        return JudgeVote(
            judge_id=self.id,
            decision=decision,
            confidence=confidence,
            weight=self.weight,
            justification=justification,
        )
