"""
🎯 ReinforcementLayer — طبقة التعلم المعزز السيادي
تراقب كل صفقة منتهية وتعدّل أوزان القضاة في KarmaLedger.
تحفظ "Golden Patterns" — الأنماط الناجحة للاسترشاد بها مستقبلاً.
"""
import json
import logging
import os
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class ReinforcementLayer:
    """
    طبقة التعلم المعزز السيادي.

    تراقب كل صفقة مكتملة وتُعدّل وزن القاضي المسؤول عنها
    عبر `KarmaLedger`. تحفظ الأنماط الذهبية (Golden Patterns)
    التي تميّز شروط السوق الناجحة لتوجيه القرارات المستقبلية.

    مستويات المكافأة/العقوبة:
    - ربح كبير (> +10%) : +0.10 (Big Win boost)
    - ربح عادي (> 0%)   : +0.05 (WIN_DELTA)
    - خسارة عادية       : -0.05 (LOSS_DELTA)
    - خسارة كبيرة (< -5%): -0.15 (Heavy Loss penalty)
    """

    # عتبات المكافأة/العقوبة
    WIN_DELTA: float = 0.05
    BIG_WIN_DELTA: float = 0.10
    LOSS_DELTA: float = -0.05
    HEAVY_LOSS_DELTA: float = -0.15
    BIG_WIN_THRESHOLD: float = 0.10    # 10% ربح
    HEAVY_LOSS_THRESHOLD: float = -0.05  # -5% خسارة

    def __init__(
        self,
        karma_ledger,
        patterns_path: Optional[str] = None,
        active_judges: Optional[list] = None,
    ) -> None:
        self.karma = karma_ledger
        self.patterns_path = patterns_path
        # قائمة القضاة النشطين — لحماية القاضي الأخير من الحظر
        self.active_judges: list = active_judges or []

        # إحصائيات الجلسة الحالية
        self.session_wins: int = 0
        self.session_losses: int = 0
        self.session_total_pnl: float = 0.0

        # الأنماط الذهبية المحفوظة
        self.golden_patterns: list = []

        self._load_patterns()
        logger.info(
            f"🎯 [REINFORCEMENT] ReinforcementLayer initialized. "
            f"Active judges: {len(self.active_judges)}"
        )

    # ─────────────────────────────────────────────
    # CORE: Process Closed Trade
    # ─────────────────────────────────────────────
    def process_closed_trade(
        self,
        judge_id: str,
        pnl: float,
        pnl_pct: float,
        entry_price: float,
        exit_price: float,
        direction: str,
        regime_at_entry: str,
        timestamp_ms: int,
    ) -> None:
        """
        معالجة صفقة مكتملة وتعديل وزن القاضي.

        Args:
            judge_id: معرّف القاضي المسؤول عن القرار
            pnl: الربح/الخسارة المطلقة (USDT)
            pnl_pct: الربح/الخسارة كنسبة مئوية (0.10 = 10%)
            entry_price: سعر الدخول
            exit_price: سعر الخروج
            direction: LONG أو SHORT
            regime_at_entry: نظام السوق عند الدخول (TREND / RANGE / ...)
            timestamp_ms: وقت الصفقة بالميلي ثانية
        """
        delta = self._calculate_delta(pnl_pct)
        self._apply_delta_to_karma(judge_id, delta, pnl_pct)

        # تحديث إحصائيات الجلسة
        self.session_total_pnl += pnl
        if pnl > 0:
            self.session_wins += 1
        else:
            self.session_losses += 1

        # حفظ النمط الذهبي إن كان الربح ممتازاً
        if pnl_pct >= self.BIG_WIN_THRESHOLD:
            self._record_golden_pattern(
                judge_id=judge_id,
                direction=direction,
                regime=regime_at_entry,
                pnl_pct=pnl_pct,
                entry_price=entry_price,
                exit_price=exit_price,
                timestamp_ms=timestamp_ms,
            )

        log_level = logging.INFO if pnl > 0 else logging.WARNING
        logger.log(
            log_level,
            f"🎯 [REINFORCEMENT] Judge={judge_id} | "
            f"PnL={pnl_pct:+.2%} | "
            f"Delta={delta:+.2f} | "
            f"Regime={regime_at_entry}"
        )

    # ─────────────────────────────────────────────
    # KARMA ADJUSTMENT
    # ─────────────────────────────────────────────
    def _calculate_delta(self, pnl_pct: float) -> float:
        """حساب حجم التعديل بناءً على الأداء."""
        if pnl_pct >= self.BIG_WIN_THRESHOLD:
            return self.BIG_WIN_DELTA
        elif pnl_pct > 0:
            return self.WIN_DELTA
        elif pnl_pct <= self.HEAVY_LOSS_THRESHOLD:
            return self.HEAVY_LOSS_DELTA
        else:
            return self.LOSS_DELTA

    def _apply_delta_to_karma(
        self,
        judge_id: str,
        delta: float,
        pnl_pct: float,
    ) -> None:
        """تطبيق التعديل مباشرة على وزن القاضي في KarmaLedger."""
        current_weight = self.karma.judges_weights.get(judge_id, 1.0)
        new_weight = max(0.0, min(3.0, current_weight + delta))  # مقيّد بين 0 و 3

        # ─── قاعدة آخر القضاة: لا نُنفي القاضي الأخير أبداً ───
        is_last_judge = (
            len(self.active_judges) <= 1
            or sum(
                1 for j in self.active_judges
                if self.karma.judges_weights.get(j, 1.0) >= self.karma.BAN_THRESHOLD
                   and j != judge_id
            ) == 0
        )
        if is_last_judge and new_weight < self.karma.BAN_THRESHOLD:
            # نُثبّت عند الحد الأمان (فوق BAN_THRESHOLD بهامش صغير)
            safe_floor = self.karma.BAN_THRESHOLD + 0.05
            new_weight = safe_floor
            logger.warning(
                f"🛡️ [LAST JUDGE PROTECTION] {judge_id} protected from ban! "
                f"Weight floored at {safe_floor:.2f} "
                f"(would have been {self.karma.judges_weights.get(judge_id, 1.0) + delta:.3f})"
            )

        self.karma.judges_weights[judge_id] = new_weight
        self.karma._save()

        logger.info(
            f"⚖️ [KARMA] {judge_id}: "
            f"{current_weight:.3f} → {new_weight:.3f} "
            f"({'🟢' if delta > 0 else '🔴'} {delta:+.2f}) | "
            f"PnL={pnl_pct:+.2%}"
        )

        # تحذير إذا اقترب من الحظر (لكنه محمي)
        if new_weight < self.karma.BAN_THRESHOLD + 0.1:
            logger.warning(
                f"⚠️ [KARMA] Judge {judge_id} is weak! "
                f"Weight={new_weight:.3f} (near ban threshold={self.karma.BAN_THRESHOLD})"
            )

    # ─────────────────────────────────────────────
    # GOLDEN PATTERNS
    # ─────────────────────────────────────────────
    def _record_golden_pattern(
        self,
        judge_id: str,
        direction: str,
        regime: str,
        pnl_pct: float,
        entry_price: float,
        exit_price: float,
        timestamp_ms: int,
    ) -> None:
        """حفظ نمط ذهبي (صفقة ممتازة) للاسترشاد به."""
        pattern = {
            "judge_id": judge_id,
            "direction": direction,
            "regime": regime,
            "pnl_pct": round(pnl_pct, 4),
            "entry_price": entry_price,
            "exit_price": exit_price,
            "timestamp_ms": timestamp_ms,
            "recorded_at": datetime.now().isoformat(),
        }
        self.golden_patterns.append(pattern)
        self._save_patterns()
        logger.info(
            f"🌟 [GOLDEN PATTERN] Recorded! "
            f"Judge={judge_id} | {direction} | PnL={pnl_pct:+.2%} | Regime={regime}"
        )

    def get_best_regime_for_judge(self, judge_id: str) -> Optional[str]:
        """
        أفضل نظام سوق لقاضٍ معيّن بناءً على الأنماط الذهبية.
        مفيد لتوجيه القرارات: "هذا القاضي يؤدي أفضل في TREND"
        """
        judge_patterns = [p for p in self.golden_patterns if p["judge_id"] == judge_id]
        if not judge_patterns:
            return None
        regime_counts: dict = {}
        for p in judge_patterns:
            regime_counts[p["regime"]] = regime_counts.get(p["regime"], 0) + 1
        return max(regime_counts, key=regime_counts.get)

    def get_session_summary(self) -> dict:
        """ملخص أداء الجلسة الحالية."""
        total = self.session_wins + self.session_losses
        win_rate = self.session_wins / total if total > 0 else 0.0
        return {
            "wins": self.session_wins,
            "losses": self.session_losses,
            "total_pnl": round(self.session_total_pnl, 2),
            "win_rate": round(win_rate, 3),
            "golden_patterns_total": len(self.golden_patterns),
        }

    # ─────────────────────────────────────────────
    # PERSISTENCE
    # ─────────────────────────────────────────────
    def _save_patterns(self) -> None:
        """حفظ الأنماط الذهبية على القرص."""
        if not self.patterns_path:
            return
        try:
            os.makedirs(os.path.dirname(self.patterns_path), exist_ok=True)
            with open(self.patterns_path, 'w', encoding='utf-8') as f:
                json.dump(self.golden_patterns, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"🎯 [REINFORCEMENT] Failed to save patterns: {e}")

    def _load_patterns(self) -> None:
        """تحميل الأنماط الذهبية من القرص."""
        if not self.patterns_path or not os.path.exists(self.patterns_path):
            return
        try:
            with open(self.patterns_path, 'r', encoding='utf-8') as f:
                self.golden_patterns = json.load(f)
            logger.info(
                f"🌟 [REINFORCEMENT] Loaded {len(self.golden_patterns)} golden patterns."
            )
        except Exception as e:
            logger.error(f"🎯 [REINFORCEMENT] Failed to load patterns: {e}")
