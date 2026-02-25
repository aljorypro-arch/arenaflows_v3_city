"""
🧠 AIMetaMemory — ذاكرة الحاكم التراكمية السيادية
تحتفظ بإحصائيات أنظمة السوق عبر الجلسات المتعددة.
تُحمَّل من القرص عند الإنشاء وتُحفَظ عند الإغلاق.
"""
import json
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)


class AIMetaMemory:
    """
    ذاكرة الحاكم الذكي.

    تتراكم عبر الجلسات:
    - عدد الجلسات المُنجَزة
    - إحصائيات أنظمة السوق (TREND / RANGE / INSTABILITY...)
    - كثافة أحداث الانهيار (collapse_imminent)
    - متوسط flashback_risk التاريخي
    """

    def __init__(self, memory_path: Optional[str] = None) -> None:
        self.memory_path = memory_path

        # ذاكرة الجلسة الحالية (in-memory)
        self.regime_history: list = []
        self.flashback_events: list = []

        # إحصائيات تراكمية عبر الجلسات
        self.session_count: int = 0
        self.regime_stats: dict = {}       # {regime_name: count}
        self.total_collapses: int = 0
        self.total_states_seen: int = 0
        self.avg_flashback_risk: float = 0.0

        self._load()

    # ─────────────────────────────────────────────
    # CORE: Record & Query
    # ─────────────────────────────────────────────
    def record_state(self, state) -> None:
        """تسجيل حالة السوق الحالية في الذاكرة."""
        self.regime_history.append(state)

        if state.collapse_imminent:
            self.flashback_events.append(state)

    def recent_flashback_density(self, window: int = 20) -> float:
        """كثافة أحداث الانهيار في آخر N حالة."""
        recent = self.regime_history[-window:]
        if not recent:
            return 0.0
        events = sum(1 for s in recent if s.collapse_imminent)
        return events / len(recent)

    def get_historical_regime_bias(self) -> dict:
        """
        توجه السوق التاريخي عبر جميع الجلسات.
        مثال: {'TREND': 0.45, 'RANGE': 0.30, 'INSTABILITY': 0.25}
        """
        if not self.regime_stats or self.total_states_seen == 0:
            return {}
        return {
            regime: count / self.total_states_seen
            for regime, count in self.regime_stats.items()
        }

    def get_historical_collapse_rate(self) -> float:
        """نسبة أحداث الانهيار تاريخياً."""
        if self.total_states_seen == 0:
            return 0.0
        return self.total_collapses / self.total_states_seen

    # ─────────────────────────────────────────────
    # PERSISTENCE: Save & Load
    # ─────────────────────────────────────────────
    def commit_session(self) -> None:
        """
        إغلاق الجلسة الحالية وتحديث الإحصائيات التراكمية.
        يجب استدعاؤها في نهاية كل تشغيل.
        """
        self.session_count += 1

        for state in self.regime_history:
            regime_name = state.regime.name
            self.regime_stats[regime_name] = self.regime_stats.get(regime_name, 0) + 1
            self.total_states_seen += 1
            if state.collapse_imminent:
                self.total_collapses += 1

        # تحديث متوسط flashback_risk
        risks = [s.flashback_risk for s in self.regime_history if hasattr(s, 'flashback_risk')]
        if risks:
            session_avg = sum(risks) / len(risks)
            # Moving average مرجّح
            alpha = 0.3
            self.avg_flashback_risk = (
                alpha * session_avg + (1 - alpha) * self.avg_flashback_risk
            )

        self.save()
        logger.info(
            f"🧠 [MEMORY] Session #{self.session_count} committed. "
            f"Total states: {self.total_states_seen} | "
            f"Collapses: {self.total_collapses} | "
            f"Avg risk: {self.avg_flashback_risk:.3f}"
        )

    def save(self) -> None:
        """حفظ الذاكرة التراكمية على القرص."""
        if not self.memory_path:
            return
        try:
            os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
            payload = {
                "session_count": self.session_count,
                "regime_stats": self.regime_stats,
                "total_collapses": self.total_collapses,
                "total_states_seen": self.total_states_seen,
                "avg_flashback_risk": self.avg_flashback_risk,
            }
            with open(self.memory_path, 'w', encoding='utf-8') as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
            logger.debug(f"🧠 [MEMORY] Saved to {self.memory_path}")
        except Exception as e:
            logger.error(f"🧠 [MEMORY] Failed to save: {e}")

    def _load(self) -> None:
        """تحميل الذاكرة التراكمية من القرص (إن وجدت)."""
        if not self.memory_path or not os.path.exists(self.memory_path):
            return
        try:
            with open(self.memory_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.session_count = data.get("session_count", 0)
            self.regime_stats = data.get("regime_stats", {})
            self.total_collapses = data.get("total_collapses", 0)
            self.total_states_seen = data.get("total_states_seen", 0)
            self.avg_flashback_risk = data.get("avg_flashback_risk", 0.0)
            logger.info(
                f"🧠 [MEMORY] Loaded Session #{self.session_count} history. "
                f"States seen: {self.total_states_seen}"
            )
        except Exception as e:
            logger.error(f"🧠 [MEMORY] Failed to load: {e}")