import logging
import asyncio
from typing import Dict, List, Any, Optional
from src.core.bus import MessageBus, ArenaEvent
from src.core.config import COURT_LENIENCY
from src.core.agent import BaseAgent

logger = logging.getLogger("ArenaFlows.Court.MetaJudge")

class MetaJudge(BaseAgent):
    """
    القاضي الأعلى (The Meta-Judge).
    حارس الدستور السيادي ومراقب النزاهة القضائية.
    """
    def __init__(self, name: str, bus: MessageBus, vault: Optional[Any] = None):
        super().__init__(name, bus)
        self.vault = vault
        self.sovereign_rules = {
            "MIN_TRUST_THRESHOLD": 0.3,
            "MAX_STRIKES_ALLOWED": 5,
            "FORCE_WAIT_ON_DISAGREEMENT": True
        }
        self.trust_scores = {}
        self.strikes = {}

    async def setup(self):
        self.logger.info("ديوان القاضي الأعلى مفتوح.. نراقب نزاهة المحكمة.")
        # متابعة تحديثات الثقة من محرك الثقة
        self.subscribe("trust.update", self.on_trust_update)
        # مراجعة الحكم قبل التفويض النهائي (Veto Layer)
        self.subscribe("court.review_request", self.on_review_request)

    async def on_trust_update(self, event: ArenaEvent):
        """تحديث سجلات الثقة المحلية للقاضي الأعلى."""
        payload = event.payload
        self.trust_scores = payload.get("trust_levels", {})
        self.strikes = payload.get("strikes", {})

    async def on_review_request(self, event: ArenaEvent):
        """مراجعة الحكم النهائي وتفعيل الفيتو إذا لزم الأمر."""
        payload = event.payload
        case_id = payload.get("case_id")
        verdict = payload.get("verdict")
        testimonies = payload.get("testimonies")
        
        self.logger.info(f"🧐 القاضي الأعلى يراجع القضية {case_id}...")
        
        rejection_reason = await self._check_constitution(verdict, testimonies)
        
        if rejection_reason:
            # Controlled Leakage Check (The Leniency Protocol)
            leakage_activated = False
            if COURT_LENIENCY.ENABLED and COURT_LENIENCY.CONTROLLED_LEAKAGE_RATE > 0:
                 # شرط التسرب: يجب أن يكون هناك سبب للرفض (Veto) لكن النتيجة ليست كارثية (WAIT)
                 # ويجب أن يكون هناك سكور ولو بسيط (لا نقبل تسرب الصفر المطلق)
                 current_score = verdict.get("score", 0)
                 if 0.35 <= abs(current_score) <= 0.65: # تسرب في المنطقة الرمادية فقط
                     import random
                     if random.random() < COURT_LENIENCY.CONTROLLED_LEAKAGE_RATE:
                         self.logger.warning(f"🔓 تسرب محكوم (Controlled Leakage)! تم تجاوز الفيتو للقضية {case_id} لاختبار الواقع.")
                         rejection_reason = None # إلغاء الرفض
                         leakage_activated = True
                         verdict["metadata"] = verdict.get("metadata", {})
                         verdict["metadata"]["leakage"] = True

            if not leakage_activated:
                self.logger.warning(f"🚫 فيتو سيادي! تم رفض الحكم للقضية {case_id}. السبب: {rejection_reason}")
                await self.emit("court.veto", {
                    "case_id": case_id,
                    "reason": rejection_reason,
                    "original_verdict": verdict
                })
                return # إنهاء إذا لم يتم التفعيل

        else:
            self.logger.info(f"✅ القاضي الأعلى يصدق على الحكم للقضية {case_id}.")
            await self.emit("court.approve_mandate", {
                "case_id": case_id,
                "verdict": verdict
            })

    async def _check_constitution(self, verdict: dict, testimonies: list) -> Optional[str]:
        """فحص تطابق الحكم مع مواد الدستور السيادي."""
        
        # 1. فحص الثقة (Accountability Layer)
        for t in testimonies:
            judge = t.get("judge_name")
            trust = self.trust_scores.get(judge, 1.0)
            if trust < self.sovereign_rules["MIN_TRUST_THRESHOLD"]:
                if verdict["action"] != "WAIT":
                    return f"Judge [{judge}] has critical trust drift ({trust:.2f}). Decision suspended."

        # 2. فحص الانسجام (Consistency Layer)
        # إذا كان هناك تناقض حاد (Buy vs Sell) بأوزان متقاربة، نفرض الصمت
        actions = [t.get("action") for t in testimonies]
        if "BUY" in actions and "SELL" in actions:
            if verdict["action"] != "WAIT":
                return "Constitutional Disagreement: Buy and Sell signals clash. High risk of trap."

        # 3. قاعدة الصمت السيادي (Article 11) - Modified by Sovereign Decree
        if verdict.get("score", 0) < 0.40 and verdict["action"] not in ["WAIT", "HOLD"]:
            return "Insufficient Evidence: Sovereign Silence (WAIT) enforced due to score < 0.40."

        # 4. فحص السوابق (Deep Memory Layer)
        if self.vault:
            precedents = await self.vault.get_recent_precedents(verdict["action"], limit=5)
            failed_precedents = [p for p in precedents if p.get("is_correct") == 0]
            
            if len(failed_precedents) >= 3:
                return f"High Failure Precedence: Last {len(failed_precedents)} outcomes for '{verdict['action']}' failed. Risk of trap identified from Deep Memory."

        return None
