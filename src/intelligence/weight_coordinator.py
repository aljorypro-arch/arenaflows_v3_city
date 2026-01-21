import logging
import asyncio
from typing import Dict, Optional
from datetime import datetime, timedelta
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

logger = logging.getLogger("ArenaFlows.Intelligence.WeightCoordinator")

class WeightCoordinator(BaseAgent):
    """
    منسق الأوزان المركزي (Weight Coordinator).
    يستقبل إشارات التعديل من جميع المصادر ويدمجها بذكاء لمنع الازدواجية.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.signals = {
            "anomaly": None,      # من AnomalyDetector
            "trust": None,        # من TrustEngine
            "governor": None      # من Governor
        }
        self.priorities = {
            "governor": 1.0,      # أعلى أولوية (أحداث حرجة)
            "trust": 0.7,         # أولوية متوسطة (نتائج حقيقية)
            "anomaly": 0.5        # أولوية منخفضة (تصحيح تدريجي)
        }
        self.final_weights = {
            "WaveJudge": 0.4,
            "Oracle": 0.3,
            "Chronos": 0.3
        }

    async def setup(self):
        self.logger.info("⚖️ منسق الأوزان المركزي نشط.. نراقب إشارات التعديل من جميع المصادر.")
        self.subscribe("weights.suggest", self.on_weight_signal)
        self.subscribe("court.request_weights", self.on_weight_request)

    async def on_weight_signal(self, event: ArenaEvent):
        """استقبال إشارة تعديل من أي مصدر"""
        source = event.payload.get("source")  # anomaly/trust/governor
        suggested_weights = event.payload.get("weights")
        confidence = event.payload.get("confidence", 0.5)
        
        if source not in self.signals:
            self.logger.warning(f"⚠️ مصدر غير معروف: {source}")
            return
        
        # تخزين الإشارة
        self.signals[source] = {
            "weights": suggested_weights,
            "timestamp": datetime.now(),
            "confidence": confidence
        }
        
        self.logger.info(f"📊 استقبال إشارة من [{source}] بثقة {confidence:.2f}")
        
        # دمج الإشارات
        self.final_weights = self._blend_signals()
        
        self.logger.info(f"⚖️ الأوزان المدمجة: {self.final_weights}")
        
        # 📢 بث الأوزان المحدثة للنظام (للأرشفة والعرض)
        await self.emit("weights.broadcast", {
            "timestamp": datetime.now().isoformat(),
            "weights": self.final_weights
        })

    async def on_weight_request(self, event: ArenaEvent):
        """الرد على المحكمة بالأوزان المنسقة"""
        case_id = event.payload.get("case_id")
        await self.emit("court.provide_weights", {
            "case_id": case_id,
            "regime": "COORDINATED",
            "weights": self.final_weights
        })

    def _blend_signals(self) -> Dict[str, float]:
        """
        دمج ذكي للإشارات بناءً على:
        1. الأولوية (Priority)
        2. حداثة الإشارة (Freshness)
        3. ثقة المصدر (Confidence)
        """
        base_weights = {"WaveJudge": 0.4, "Oracle": 0.3, "Chronos": 0.3}
        
        for source in ["governor", "trust", "anomaly"]:
            signal = self.signals.get(source)
            if not signal:
                continue
            
            # حساب "قوة التأثير"
            age_seconds = (datetime.now() - signal["timestamp"]).total_seconds()
            freshness = max(0, 1 - (age_seconds / 3600))  # تتلاشى بعد ساعة
            
            influence = (
                self.priorities[source] * 
                freshness * 
                signal["confidence"]
            )
            
            # دمج تدريجي
            for judge, weight in signal["weights"].items():
                if judge in base_weights:
                    base_weights[judge] = (
                        base_weights[judge] * (1 - influence) + 
                        weight * influence
                    )
        
        # تطبيع الأوزان (المجموع = 1.0)
        total = sum(base_weights.values())
        if total > 0:
            return {k: round(v/total, 4) for k, v in base_weights.items()}
        return base_weights
