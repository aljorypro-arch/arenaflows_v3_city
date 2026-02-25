"""
🏛️ SovereignGovernor — الحاكم الأعلى لنظام ArenaFlows
يتخذ قرارات المشاركة وإدارة المخاطر بناءً على حالة السوق.
يحتفظ الآن بذاكرة دائمة عبر الجلسات المتعددة.
"""
import json
import logging
import os
from typing import Optional

from src.governor.regime_sensor import RegimeSensor
from src.governor.capital_intelligence import CapitalIntelligence
from src.governor.ai_meta_memory import AIMetaMemory
from src.governor.state_machine import SovereignState, RegimeType

logger = logging.getLogger(__name__)


class SovereignGovernor:
    """
    الحاكم السيادي الأعلى.

    الجديد: يدعم الآن الذاكرة الدائمة عبر:
    - `state_path`: مسار JSON لحفظ/تحميل حالة الحاكم
    - `memory_path`: مسار JSON لذاكرة AIMetaMemory التراكمية
    """

    def __init__(
        self,
        trades_log: Optional[str] = None,
        cognition_log: Optional[str] = None,
        state_path: Optional[str] = None,
        memory_path: Optional[str] = None,
    ) -> None:

        self.state_path = state_path
        self.trades_log = trades_log
        self.cognition_log = cognition_log

        self.sensor = RegimeSensor()
        self.capital_ai = CapitalIntelligence()
        self.memory = AIMetaMemory(memory_path=memory_path)

        self.state: SovereignState = SovereignState(
            regime=RegimeType.TRANSITION,
            flashback_risk=0.0,
            collapse_imminent=False
        )

        self.active_regime = self.state.regime
        self.risk_multiplier = 1.0

        # إحصائيات تراكمية الجلسات السابقة
        self.historical_sessions: int = 0
        self.historical_avg_risk: float = 1.0

        self._load_state()

    # ===============================
    # MAIN ENTRY (OLD COMPATIBLE CALL)
    # ===============================
    def evaluate_market_consciousness(
        self,
        market_data,
        swings
    ) -> SovereignState:
        """تحليل حالة السوق الحالية وتحديث الحاكم."""

        self.state = self.sensor.analyze(swings)
        self.active_regime = self.state.regime
        self.memory.record_state(self.state)
        self.risk_multiplier = self.capital_ai.allocate(self.state)

        # تعديل المضاعف بناءً على التاريخ التراكمي
        if self.historical_sessions > 0:
            historical_collapse_rate = self.memory.get_historical_collapse_rate()
            if historical_collapse_rate > 0.3:
                # السوق يميل تاريخياً للانهيار — تحفظ إضافي
                self.risk_multiplier *= 0.85
                logger.debug(
                    f"[GOVERNOR] Historical caution applied: "
                    f"collapse_rate={historical_collapse_rate:.2%}"
                )

        return self.state

    # ===============================
    # GOVERNOR PERMISSION GATE
    # ===============================
    def is_participation_allowed(self, strategy_name: str) -> bool:
        """بوابة الإذن: هل يُسمح للاستراتيجية بالدخول؟"""

        if self.state.collapse_imminent:
            return False

        if self.state.flashback_risk > 0.75:
            return False

        return True

    # ===============================
    # RISK ACCESSOR
    # ===============================
    def get_risk_multiplier(self) -> float:
        """المضاعف الحالي لحجم الصفقة."""
        return self.risk_multiplier

    # ===============================
    # PERSISTENCE: Save & Load
    # ===============================
    def save_state(self) -> None:
        """
        حفظ حالة الحاكم على القرص للجلسة القادمة.
        يجب استدعاؤها في نهاية كل تشغيل.
        """
        if not self.state_path:
            return
        try:
            os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
            payload = {
                "historical_sessions": self.historical_sessions + 1,
                "historical_avg_risk": round(
                    0.3 * self.risk_multiplier + 0.7 * self.historical_avg_risk, 4
                ),
                "last_regime": self.state.regime.name,
                "last_flashback_risk": round(self.state.flashback_risk, 4),
            }
            with open(self.state_path, 'w', encoding='utf-8') as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
            logger.info(
                f"🏛️ [GOVERNOR] State saved — Session #{payload['historical_sessions']} | "
                f"AvgRisk: {payload['historical_avg_risk']}"
            )
        except Exception as e:
            logger.error(f"🏛️ [GOVERNOR] Failed to save state: {e}")

    def commit_and_save(self) -> None:
        """
        إغلاق الجلسة الكاملة:
        1. تحديث إحصائيات AIMetaMemory التراكمية
        2. حفظ حالة الحاكم
        """
        self.memory.commit_session()
        self.save_state()
        logger.info("✅ [SOVEREIGN LEARNING] Session committed and saved successfully.")

    def _load_state(self) -> None:
        """تحميل حالة الحاكم من الجلسة السابقة."""
        if not self.state_path or not os.path.exists(self.state_path):
            return
        try:
            with open(self.state_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.historical_sessions = data.get("historical_sessions", 0)
            self.historical_avg_risk = data.get("historical_avg_risk", 1.0)
            last_regime = data.get("last_regime", "TRANSITION")
            logger.info(
                f"🏛️ [GOVERNOR] Loaded Session #{self.historical_sessions} history. "
                f"Last regime: {last_regime} | "
                f"Historical avg risk: {self.historical_avg_risk}"
            )
        except Exception as e:
            logger.error(f"🏛️ [GOVERNOR] Failed to load state: {e}")