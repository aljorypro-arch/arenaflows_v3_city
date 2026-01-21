import asyncio
from typing import List, Dict, Any
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
from .mizan import FaultTolerantMizan, Testimony

from datetime import datetime, timedelta
from src.core.config import COURT_LENIENCY

class CourtKernel(BaseAgent):
    """
    النواة القضائية (Court Kernel).
    تستقبل نوايا التداول وتدير عملية التصويت عبر الميزان.
    """
    def __init__(self, name: str, bus: MessageBus) -> None:
        super().__init__(name, bus)
        self.mizan = FaultTolerantMizan()
        self.pending_intents: Dict[str, List[Testimony]] = {}
        self.case_counter = 0
        self.last_strategy_execution = {} # dict[strategy_name] -> datetime

    async def setup(self) -> None:
        """الاشتراك في أحداث التقاضي."""
        self.subscribe("court.intent", self.on_intent)
        self.subscribe("court.testimony", self.on_testimony)
        self.subscribe("court.provide_weights", self.on_receive_weights)
        self.subscribe("court.approve_mandate", self.on_final_approval)
        self.subscribe("court.veto", self.on_veto)
        self.logger.info("المحكمة السيادية مفتوحة الآن لاستقبال القضايا.")

    async def on_intent(self, event: ArenaEvent) -> None:
        """استلام نية تداول مع توليد رقم قضية فريد."""
        self.case_counter += 1
        # توليد Case ID فريد عبر دمج التوقيت والعداد والمرسل
        timestamp = event.payload.get('timestamp', 'NOW')
        case_id = f"CASE-{timestamp}-{event.sender}-{self.case_counter}"
        payload = event.payload
        
        self.logger.info(f"🏛️ قضية جديدة [{case_id}] من [{event.sender}]: {payload.get('action')}")
        
        # تهيئة حالة القضية (نحفظها فوراً لضمان وجود البيانات عند الرفض)
        self.pending_intents[case_id] = {
            "hunter": event.sender,
            "motive": payload.get("basis", "No explicit motive provided"),
            "action": payload.get("action"),
            "testimonies": [], # القائمة تبدأ فارغة (قضاء مستقل)
            "received_judges": set(),
            "completion_event": asyncio.Event(),
            "custom_weights": None,
            "timestamp": timestamp,
            "symbol": payload.get("symbol", "BTCUSDT")
        }

        # 🛡️ الخطوة 0: فحص حراس البوابة (The First Gatekeeper check)
        # نسأل Chronos مباشرة عن حالة البوابة قبل فتح القضية
        is_gate_open = await self.ask_agent("chronos", "is_gold_window")
        
        # Shadow Bypass Logic (Leniency Protocol)
        bypass_active = False
        if not is_gate_open:
            if COURT_LENIENCY.ENABLED and COURT_LENIENCY.SHADOW_EXECUTION:
                self.logger.warning(f"👻 وضع الظل نشط: تجاهل إغلاق البوابة للقضية {case_id} لغايات التعلم.")
                bypass_active = True
            else:
                self.logger.warning(f"🚫 البوابة موصدة! فيتو زمني للقضية {case_id} من {event.sender}.")
                await self.emit("court.veto", {
                    "case_id": case_id,
                    "source": "Chronos",
                    "reason": "Outside Trading Window (Gate Restricted)"
                })
                return

        # 🛡️ الخطوة 0.5: تبريد الاستراتيجيات (Strategy Cooldown)
        # إذا تم تفعيل التساهل (أو حتى بدونه إذا أردنا)، نمنع الاستراتيجية من الإغراق
        if COURT_LENIENCY.ENABLED:
            strategy = event.sender
            last_time = self.last_strategy_execution.get(strategy)
            if last_time:
                 elapsed = (datetime.now() - last_time).total_seconds() / 60
                 if elapsed < COURT_LENIENCY.STRATEGY_COOLDOWN_MINUTES:
                     self.logger.warning(f"🧊 تبريد إجباري لاستراتيجية [{strategy}]. متبقي {COURT_LENIENCY.STRATEGY_COOLDOWN_MINUTES - elapsed:.1f} دقيقة.")
                     await self.emit("court.veto", {
                        "case_id": case_id,
                        "source": "CourtKernel",
                        "reason": f"Strategy Cooldown (elapsed {elapsed:.1f}m)"
                     })
                     return
        
        # طلب الأوزان السيادية لهذه القضية
        await self.emit("court.request_weights", {"case_id": case_id})
        
        # طلب الشهادة مع تمرير الـ case_id
        await self.emit("court.request_testimony", {
            "case_id": case_id,
            "symbol": payload.get("symbol"),
            "action": payload.get("action"),
            "price": payload.get("price", 0.0)
        })
        
        # 2. انتظار النصاب القانوني (Smart Wait)
        # ننتظر حتى يكتمل النصاب المحدد في الميزان، أو نفاد الصبر (5 ثوان)
        try:
            # زيادة المهلة لـ 5 ثوانٍ للسماح للقضاة الأذكياء بالرد (مثل DeepSeek)
            # ولكن بمجرد اكتمال النصاب (في on_testimony)، سننطلق فوراً
            await asyncio.wait_for(self.pending_intents[case_id]["completion_event"].wait(), timeout=5.0)
            self.logger.info(f"⚡ اكتمل النصاب للقضية {case_id} وانطلقت المطرقة.")
        except asyncio.TimeoutError:
            self.logger.warning(f"⚠️ انتهاء مهلة المداولة السيادية (5s) للقضية {case_id}. سنحكم بمن حضر.")
            
        await self._close_case(case_id)
            
    async def on_receive_weights(self, event: ArenaEvent):
        """استلام الأوزان الديناميكية من الحاكم."""
        payload = event.payload
        case_id = payload.get("case_id")
        if case_id in self.pending_intents:
            self.pending_intents[case_id]["custom_weights"] = payload.get("weights")
            self.logger.debug(f"⚖️ تم تطبيق أوزان سيادية خاصة {payload.get('regime')} للقضية {case_id}")

    async def on_testimony(self, event: ArenaEvent) -> None:
        """استلام شهادة وربطها برقم القضية الصحيح."""
        payload = event.payload
        case_id = payload.get("case_id")
        
        if case_id in self.pending_intents:
            case_data = self.pending_intents[case_id]
            
            # تسجيل الشهادة
            # نستخدم weights.get للتأكد من الوزن، لكن الشهادة تحمل بياناتها
            testimony = Testimony(
                judge_name=event.sender,
                action=payload.get("action"),
                confidence=payload.get("confidence", 0.0),
                weight=0.1 # الوزن الفعلي يحسب في Mizan.calculate
            )
            case_data["testimonies"].append(testimony)
            case_data["received_judges"].add(event.sender)
            
            self.logger.debug(f"⚖️ شهادة من [{event.sender}] للقضية {case_id}")
            
            # التحقق من النصاب (Dynamic Quorum Check)
            # نسأل الميزان: هل من حضر يكفي للحكم؟
            if self.mizan.has_quorum(case_data["received_judges"]):
                if not case_data["completion_event"].is_set():
                    case_data["completion_event"].set()

    async def on_final_approval(self, event: ArenaEvent):
        """إصدار التفويض النهائي بعد موافقة القاضي الأعلى."""
        payload = event.payload
        case_id = payload.get("case_id")
        verdict = payload.get("verdict")
        
        # استرجاع البيانات الأصلية من الذاكرة المعلقة
        case_data = self.pending_intents.get(case_id, {})
        testimonies = case_data.get("testimonies", [])
        
        await self.emit("court.mandate", {
            "case_id": case_id,
            "timestamp": case_data.get("timestamp"),
            "symbol": case_data.get("symbol"),
            "hunter": case_data.get("hunter"),
            "motive": case_data.get("motive"),
            "verdict": verdict,
            "testimonies": [vars(t) if not isinstance(t, dict) else t for t in testimonies],
            "status": "APPROVED"
        })

        # تحديث توقيت آخر تنفيذ للاستراتيجية (لتفعيل التبريد)
        if COURT_LENIENCY.ENABLED:
            self.last_strategy_execution[case_data.get("hunter")] = datetime.now()

        # تنظيف الذاكرة بعد الموافقة النهائية

        if case_id in self.pending_intents:
            del self.pending_intents[case_id]

    async def on_veto(self, event: ArenaEvent):
        """إلغاء القضية عند تفعيل الفيتو السيادي."""
        payload = event.payload
        case_id = payload.get("case_id")
        reason = payload.get("reason")
        
        # استرجاع البيانات الأصلية قبل الحذف
        case_data = self.pending_intents.get(case_id, {})
        testimonies = case_data.get("testimonies", [])

        self.logger.warning(f"⚖️ تم تطبيق الفيتو على القضية {case_id}: {reason}")
        await self.emit("court.mandate", {
            "case_id": case_id,
            "timestamp": case_data.get("timestamp"),
            "symbol": case_data.get("symbol"),
            "hunter": case_data.get("hunter"),
            "motive": case_data.get("motive"),
            "verdict": {"action": "WAIT", "score": 0.0},
            "testimonies": [vars(t) if not isinstance(t, dict) else t for t in testimonies],
            "status": "VETOED",
            "reason": reason
        })
        # تنظيف الذاكرة بعد الفيتو
        if case_id in self.pending_intents:
            del self.pending_intents[case_id]

    async def _close_case(self, case_id: str) -> None:
        """إرسال الحكم للمراجعة من قبل القاضي الأعلى."""
        if case_id not in self.pending_intents:
            return

        case_data = self.pending_intents[case_id]
        testimonies = case_data["testimonies"]
        weights = case_data.get("custom_weights")
        
        verdict = self.mizan.calculate(testimonies, custom_weights=weights)
        
        self.logger.info(f"⚖️ ميزان أولية للقضية {case_id}: {verdict['action']} ({verdict['score']})")
        
        # طلب مراجعة الحكم من القاضي الأعلى (The Meta-Judge)
        await self.emit("court.review_request", {
            "case_id": case_id,
            "verdict": verdict,
            "testimonies": [vars(t) for t in testimonies]
        })
        
        # لا نحذف القضية هنا، بل ننتظر قرار القاضي الأعلى في on_final_approval أو on_veto
