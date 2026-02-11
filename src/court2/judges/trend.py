# src/court2/judges/trend.py
from .base import Judge
from ..types import JudgeVote, MarketVector
import pandas as pd
import logging
from src.libraries.indicators.swingmacd.swingmacd_fusion import SwingMACD_Fusion

logger = logging.getLogger(__name__)

class Judge_Trend(Judge):
    """
    قاضي الاتجاه السيادي (Sovereign Trend Judge) - نسخة "قوى القوى"
    يعتمد على محرك SwingMACD Fusion الذي يدمج بين سرعة المحرك السيادي 
    وذكاء موجات إليوت (v16) والذكاء الاصطناعي.

    Attributes:
        weight (float): وزن القاضي في التصويت.
        engine (SwingMACD_Fusion): محرك الدمج الموحد.
    """
    def __init__(self, weight: float = 4.0):
        self.id = "Judge_Trend"
        self.name = self.id
        self.weight = weight
        self.engine = SwingMACD_Fusion()

    async def vote(self, market: MarketVector) -> JudgeVote:
        """
        تحليل الاتجاه باستخدام "قوى القوى" وإصدار قرار سيادي.

        Args:
            market (MarketVector): يحتوي على البيانات اللازمة (df أو candles).

        Returns:
            JudgeVote: قرار القاضي المدعوم بالأدلة الجنائية للموجات.
        """
        # 1. استخراج أو بناء DataFrame
        df = getattr(market, "df", None)
        if df is None or df.empty:
            raw_candles = getattr(market, "candles", [])
            if raw_candles:
                df = pd.DataFrame(raw_candles)
            else:
                logger.warning(f"⚠️ {self.id}: بيانات السوق مفقودة.")
                return JudgeVote(self.id, "WAIT", 0.0, 0.0, "MISSING_DATA")

        try:
            # 2. تنفيذ بروتوكول الدمج (Fusion Protocol)
            # ينتج عن هذا "قرار هولوغرافي" يجمع كل القوى
            # تشغيل المحرك في خيط منفصل لتجنب تجميد النظام
            import asyncio
            decision_data = await asyncio.to_thread(self.engine.calculate, df)
            
            # 3. ترجمة القرار إلى نظام المحكمة
            raw_signal = decision_data.signal # "STRONG_BUY", "BUY", "NEUTRAL", etc.
            confidence = decision_data.confidence / 100.0 # تحويل إلى 0..1
            
            # تعليل سيادي يجمع بين المسار (Trend) والموجة (Wave)
            justification = f"{decision_data.primary_trend} | {decision_data.wave_context} | {decision_data.market_intent}"
            if decision_data.warnings:
                justification += f" (⚠️ {', '.join(decision_data.warnings)})"

            # تحويل الإشارات إلى فئات التصويت
            if "BUY" in raw_signal:
                decision = "BUY"
            elif "SELL" in raw_signal:
                decision = "SELL"
            elif raw_signal == "CAUTION":
                # 🎯 Sovereign Override: Allow CAUTION to stay as potential entry in bull trend
                decision = "BUY" if decision_data.primary_trend == "BULLISH" else "WAIT"
                confidence = decision_data.confidence / 100.0
            else:
                decision = "WAIT"

            return JudgeVote(
                judge_id=self.id,
                decision=decision,
                confidence=confidence,
                weight=self.weight,
                justification=justification
            )

        except Exception as e:
            logger.error(f"❌ {self.id} Fusion Error: {e}", exc_info=True)
            return JudgeVote(self.id, "WAIT", 0.0, 0.0, f"FUSION_ERROR: {str(e)}")
