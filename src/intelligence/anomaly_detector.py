import logging
import asyncio
from typing import Dict, List
from collections import defaultdict, deque
from datetime import datetime
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

logger = logging.getLogger("ArenaFlows.Intelligence.AnomalyDetector")

class AnomalyDetector(BaseAgent):
    """
    مراقب الشذوذ القضائي (Anomaly Detector).
    يرصد الأنماط الثابتة في التصويت ويقترح تعديلات للأوزان.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.voting_history = defaultdict(lambda: deque(maxlen=100))
        self.confidence_history = defaultdict(lambda: deque(maxlen=100))
        self.analysis_interval = 50  # تحليل كل 50 قضية

    async def setup(self):
        self.logger.info("🔍 مراقب الشذوذ القضائي نشط.. نرصد الأنماط الثابتة.")
        self.subscribe("court.mandate", self.on_verdict_issued)

    async def on_verdict_issued(self, event: ArenaEvent):
        """تسجيل الشهادات لتحليل الأنماط"""
        testimonies = event.payload.get("testimonies", [])
        
        for t in testimonies:
            judge = t.get("judge_name")
            action = t.get("action")
            confidence = t.get("confidence", 0.5)
            
            self.voting_history[judge].append(action)
            self.confidence_history[judge].append(confidence)
        
        # تحليل دوري
        total_cases = sum(len(h) for h in self.voting_history.values())
        if total_cases > 0 and total_cases % self.analysis_interval == 0:
            await self._analyze_and_suggest()

    async def _analyze_and_suggest(self):
        """تحليل الأنماط واقتراح تعديلات"""
        suggested_weights = {}
        
        for judge, actions in self.voting_history.items():
            if len(actions) < 10:
                continue
            
            # حساب درجة التنوع
            unique_actions = len(set(actions))
            diversity_score = unique_actions / len(set(["BUY", "SELL", "WAIT", "HOLD", "NEUTRAL"]))
            
            # حساب تباين الثقة
            confidences = list(self.confidence_history[judge])
            if len(confidences) > 1:
                avg_conf = sum(confidences) / len(confidences)
                variance = sum((c - avg_conf) ** 2 for c in confidences) / len(confidences)
                confidence_dynamic = variance ** 0.5
            else:
                confidence_dynamic = 0
            
            # اقتراح الوزن بناءً على التحليل
            if diversity_score < 0.2:
                # روبوت (يصوت نفس الشيء دائماً)
                suggested_weight = 0.05
                self.logger.warning(f"🚨 [{judge}] يبدو كروبوت! تنوع = {diversity_score:.2f}")
            elif diversity_score > 0.5 and confidence_dynamic > 0.1:
                # ديناميكي وصحي
                suggested_weight = 0.35
                self.logger.info(f"✅ [{judge}] ديناميكي وصحي! تنوع = {diversity_score:.2f}")
            else:
                # متوسط
                suggested_weight = 0.20
            
            suggested_weights[judge] = suggested_weight
        
        if suggested_weights:
            # تطبيع الأوزان
            total = sum(suggested_weights.values())
            normalized = {k: round(v/total, 4) for k, v in suggested_weights.items()}
            
            # إرسال الاقتراح للمنسق
            await self.emit("weights.suggest", {
                "source": "anomaly",
                "weights": normalized,
                "confidence": 0.6,
                "reason": "Pattern-based adjustment"
            })
            
            self.logger.info(f"📊 اقتراح أوزان جديدة: {normalized}")
