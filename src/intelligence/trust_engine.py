import logging
import asyncio
from src.core.config import COURT_LENIENCY
from typing import Dict, List, Deque
from collections import deque
from datetime import datetime
from datetime import datetime
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
from src.core.config import COURT_LENIENCY


logger = logging.getLogger("ArenaFlows.Intelligence.TrustEngine")

class TrustEngine(BaseAgent):
    """
    محرك الثقة (Trust Engine).
    يقوم بالتعلم الذاتي عبر مراقبة انسجام القضاة مع الواقع اللاحق للسوق.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.history: Deque = deque(maxlen=500)
        self.strikes: Dict[str, float] = {}
        self.trust_levels: Dict[str, float] = {} # 0.0 to 1.0

    async def setup(self):
        self.logger.info("محرك الثقة (Trust Engine) نشط.. نراقب صدق الحواس.")
        # الاشتراك في أحكام المحكمة وبيانات السوق للتحقق من النتائج
        self.subscribe("court.mandate", self.on_verdict_issued)
        self.subscribe("market.ohlcv", self.on_market_follow_through)

    async def on_verdict_issued(self, event: ArenaEvent):
        """تسجيل الحكم لانتظار التحقق من النتيجة لاحقاً."""
        payload = event.payload
        case_id = payload.get("case_id")
        verdict = payload.get("verdict")
        testimonies = payload.get("testimonies")
        
        # Sovereign Update: Shadow Execution Tracking
        # إذا تم تفعيل التساهل، نعتبر القضايا المرفوضة (VETOED) كأنها دخلت "ظلياً"
        is_shadow = False
        if verdict["action"] == "WAIT" and (payload.get("status") == "VETOED" or payload.get("status") == "WAIT"):
            if COURT_LENIENCY.ENABLED and COURT_LENIENCY.SHADOW_EXECUTION:
                is_shadow = True
                self.logger.info(f"👻 تتبع ظلي للقضية المرفوضة {case_id} لغايات التعلم.")
            else:
                return # تجاهل المرفوض في الوضع الصارم

        # تخزين القضية في الذاكرة لانتظار التحقق
        self.history.append({
            "case_id": case_id,
            "symbol": payload.get("symbol", "BTCUSDT"), # حفظ الرمز لضمان التوافق
            "hunter": payload.get("hunter", "UNKNOWN"),
            "motive": payload.get("motive", "No motive provided"),
            "verdict_action": verdict["action"],
            "entry_price": None, 
            "testimonies": testimonies,
            "timestamp": payload.get("timestamp", datetime.now()),
            "checked": False,
            "candles_waited": 0,
            "is_shadow": is_shadow # Flag for shadow execution
        })


    async def on_market_follow_through(self, event: ArenaEvent):
        """التحقق من انسجام قرارات القضاة مع حركة السعر اللاحقة."""
        current_price = event.payload.get("close")
        symbol = event.payload.get("symbol")
        
        for case in self.history:
            if case["checked"]: continue
            
            # حماية سيادية: لا نحدث السعر إلا إذا طابق الرمز
            if case.get("symbol") != symbol:
                continue
            
            # تسجيل سعر الدخول (أول شمعة بعد الحكم)
            if case["entry_price"] is None:
                case["entry_price"] = current_price
                continue
                
            case["candles_waited"] += 1
            
            # التحقق بعد 5 شموع
            if case["candles_waited"] >= 5:
                await self._evaluate_case(case, current_price)
                case["checked"] = True

    async def _evaluate_case(self, case: dict, final_price: float):
        """تقييم القضاة بناءً على الفرق بين سعر الدخول والسعر اللاحق."""
        entry = case["entry_price"]
        if entry == 0: return
        
        diff_pct = (final_price - entry) / entry * 100
        
        # بوابة الأمان السيادية: تجاهل القفزات غير المنطقية (بيانات فاسدة)
        if abs(diff_pct) > 15.0:
            self.logger.error(f"⚠️ تجاهل تقييم {case['case_id']}: قفزة سعرية مشبوهة ({diff_pct:.2f}%). ربما خطأ في البيانات.")
            return

        actual_trend = "HOLD"
        # زيادة الحساسية للقيم المنطقية
        if diff_pct > 0.15: actual_trend = "BUY"
        elif diff_pct < -0.15: actual_trend = "SELL"
        
        self.logger.info(f"🧐 تقييم {case['case_id']} [{case.get('symbol')}]: الواقع {actual_trend} (تغير: {diff_pct:.2f}%)")
        
        evaluation_data = {
            "case_id": case["case_id"],
            "symbol": case.get("symbol"),
            "timestamp": case.get("timestamp"),
            "hunter": case.get("hunter"),
            "motive": case.get("motive"),
            "verdict_action": case["verdict_action"],
            "entry_price": entry,
            "bottom_price": None, # للحوسبة اللاحقة
            "final_price": final_price,
            "actual_trend": actual_trend,
            "testimonies": case["testimonies"]
        }
        
        await self.emit("trust.case_evaluated", evaluation_data)
        
        for t in case["testimonies"]:
            judge = t["judge_name"]
            judge_action = t["action"]
            
            # منطق العقوبة السيادي (Sovereign Justice):
            # 1. لا عقوبة على الانتظار (WAIT/NEUTRAL)
            if judge_action in ["WAIT", "NEUTRAL", "HOLD"]:
                continue
                
            # 2. الفوز المستحق (مكافأة)
            if judge_action == actual_trend:
                self._update_trust(judge, 0.05)
            
            # 3. التناقض الصارخ (عقوبة)
            # مثلاً: القاضي يقول BUY والواقع SELL عنيف (أو العكس)
            elif (judge_action == "BUY" and actual_trend == "SELL") or \
                 (judge_action == "SELL" and actual_trend == "BUY"):
                self._update_trust(judge, -0.1)
                self.logger.warning(f"🚩 تناقض صارخ! ضربة للقاضي [{judge}] في القضية {case['case_id']}")
            
            # 4. التفاؤل/التشاؤم الخاطئ مع سوق مستقر (تنبيه دون عقوبة قاسية)
            elif actual_trend == "HOLD":
                self.logger.info(f"⚠️ تنبيه: القاضي [{judge}] كان مندفعاً بقرار {judge_action} بينما السوق مستقر.")

            # 5. منطق "المنع الذكي" أو "الفرصة الضائعة" (Shadow Learning)
            # يطبق فقط إذا كان القاضي اختار WAIT (الوضع الافتراضي للمنع)
            elif judge_action in ["WAIT", "NEUTRAL"]:
                if not case.get("is_shadow", False) and not COURT_LENIENCY.ENABLED:
                    continue # في الوضع القديم لا نحاسب على الانتظار

                # Opportunity Cost Analysis
                if actual_trend == "BUY" or actual_trend == "SELL":
                    # القاضي منع صفقة كانت ستتحرك بقوة -> فرصة ضائعة (Bad Block)
                    # عقوبة خفيفة لأن الحفاظ على رأس المال أهم من الربح الفائت
                    self._update_trust(judge, -0.05)
                    self.logger.warning(f"📉 فرصة ضائعة! القاضي [{judge}] منع حركة {actual_trend} قوية.")
                
                # Good Block (Protection) - Logic harder to prove without explicit counter-factual, 
                # but generally if Market is CHOPPY/HOLD, WAIT is good. 
                # If Market Goes OPPOSITE to hunter intent (saved us), that's HUGE.
                # Assuming Hunter intent was implied by the case context (usually BUY for now).
                # For now, we stick to "Missing Out" penalty.


    def _update_trust(self, judge: str, change: float):
        """تحديث رصيد الثقة وبثه للنظام."""
        current = self.trust_levels.get(judge, 1.0)
        new_val = max(0.1, min(1.0, current + change))
        self.trust_levels[judge] = new_val
        
        # بث تحديث الثقة
        asyncio.create_task(self.emit("trust.update", {
            "judge": judge,
            "new_trust": new_val,
            "trust_levels": self.trust_levels
        }))
        
        # إرسال اقتراح للمنسق (كل 5 تحديثات)
        if len(self.trust_levels) >= 3:
            asyncio.create_task(self._suggest_weights())

        if change < 0:
            self.logger.warning(f"📉 انخفاض مستوى الثقة in [{judge}] إلى {new_val:.2f}")
        else:
            self.logger.info(f"📈 ارتفاع مستوى الثقة in [{judge}] إلى {new_val:.2f}")
    
    async def _suggest_weights(self):
        """اقتراح أوزان بناءً على مستويات الثقة"""
        if not self.trust_levels:
            return
        
        # تحويل الثقة إلى أوزان
        suggested = {judge: trust * 0.3 for judge, trust in self.trust_levels.items()}
        total = sum(suggested.values())
        
        if total > 0:
            normalized = {k: round(v/total, 4) for k, v in suggested.items()}
            await self.emit("weights.suggest", {
                "source": "trust",
                "weights": normalized,
                "confidence": 0.8,
                "reason": "Trust-based adjustment"
            })

    def get_trust_score(self, judge: str) -> float:
        return self.trust_levels.get(judge, 1.0)
