import logging
import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger("ArenaFlows.Court.Mizan")

@dataclass
class Testimony:
    judge_name: str
    action: str  # BUY, SELL, HOLD
    confidence: float
    weight: float
    timestamp: datetime = field(default_factory=datetime.now)

class FaultTolerantMizan:
    """
    الميزان المقاوم للخطأ (Dynamic Mizan).
    يقوم بحساب القرار النهائي بناءً على القضاة المتواجدين لحظياً.
    يدعم تسجيل القضاة ديناميكياً لتجنب توقف المحكمة.
    """
    def __init__(self, config_path: str = "data/config/judges.json"):
        self.config_path = config_path
        self.judge_registry: Dict[str, float] = {}
        self.scores: Dict[str, float] = {}
        
        # تحميل القضاة من ملف التكوين أو استخدام الافتراضي
        self._load_registry()

    def _load_registry(self):
        """تحميل سجل القضاة من الملف أو استخدام القيم الافتراضية."""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.judge_registry = data.get("judges", {})
                    logger.info(f"تم تحميل {len(self.judge_registry)} قضاة من السجل.")
            except Exception as e:
                logger.error(f"فشل تحميل سجل القضاة: {e}")
                self._use_default_registry()
        else:
            self._use_default_registry()
            
        # تهيئة درجات السمعة
        for name in self.judge_registry:
            self.scores[name] = 100.0

    def _use_default_registry(self):
        """القيم الافتراضية للقضاة (الأساسيون والاحتياطيون)."""
        self.judge_registry = {
            "WaveJudge": 0.5,
            "Oracle": 0.3,
            "ContextProvost": 0.2
        }
        logger.warning("تم اعتماد ميزان القوى السيادي (الأساسي والاحتياطي).")

    def register_judge(self, name: str, weight: float):
        """تسجيل قاضٍ جديد ديناميكياً."""
        self.judge_registry[name] = weight
        if name not in self.scores:
            self.scores[name] = 100.0
        logger.info(f"👨‍⚖️ تم تسجيل القاضي الجديد [{name}] بوزن {weight}")

    def has_quorum(self, present_judges: set, threshold: float = 0.6) -> bool:
        """
        هل اكتمل النصاب القانوني؟
        النصاب = مجموع أوزان الحاضرين / مجموع أوزان المسجلين
        """
        total_registered_weight = sum(self.judge_registry.values())
        if total_registered_weight == 0: return False
        
        current_weight = sum(self.judge_registry.get(j, 0.0) for j in present_judges)
        ratio = current_weight / total_registered_weight
        
        return ratio >= threshold

    def calculate(self, testimonies: List[Testimony], custom_weights: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        حساب الميزان السيادي.
        يدعم الأوزان الديناميكية (custom_weights).
        """
        if not testimonies:
            return {"action": "HOLD", "score": 0.0, "reason": "لا توجد شهادات متوفرة"}

        # استخدام الأوزان المخصصة أو السجل الرسمي
        weights = custom_weights if custom_weights else self.judge_registry
        
        # مجموع أوزان الشهود الحاضرين فعلياً
        # ملاحظة: نستخدم get(t.judge_name, 0.1) لضمان عدم تجاهل القضاة الجدد غير المسجلين
        total_available_weight = sum(weights.get(t.judge_name, 0.1) for t in testimonies)
        
        if total_available_weight == 0:
            total_available_weight = 1.0 # تجنب القسمة على صفر

        weighted_actions = {"BUY": 0.0, "SELL": 0.0, "HOLD": 0.0, "WAIT": 0.0}
        
        for t in testimonies:
            judge_weight = weights.get(t.judge_name, 0.1)
            # الوزن الفعلي = (وزنه / مجموع أوزان المتواجدين) * ثقة القاضي
            effective_weight = (judge_weight / total_available_weight) * t.confidence
            weighted_actions[t.action] = weighted_actions.get(t.action, 0.0) + effective_weight

        # استخراج القرار الفائز
        final_action = max(weighted_actions, key=weighted_actions.get)
        final_score = weighted_actions[final_action]

        return {
            "action": final_action,
            "score": round(final_score, 4),
            "participants": [t.judge_name for t in testimonies],
            "details": weighted_actions,
            "quorum_ratio": round(total_available_weight / sum(self.judge_registry.values()), 2),
            "timestamp": datetime.now().isoformat()
        }

    def update_score(self, judge_name: str, points: float):
        """تحديث رصيد النقاط للقاضي بناءً على دقة قراره."""
        if judge_name in self.scores:
            self.scores[judge_name] += points
            logger.info(f"تحديث سمعة القاضي [{judge_name}]: {self.scores[judge_name]}")
