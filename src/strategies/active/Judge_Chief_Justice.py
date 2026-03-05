import pandas as pd
from typing import Dict, Any
from src.core.agent import BaseAgent
from src.tools.debugger.debugger_core import get_debugger

# -- الموظفون والمحققون المعتمدون --
from src.strategies.active.Judge_Sovereign_V4_Supreme_V6_gates import Strategy_Judge_Sovereign_V6_gates
from src.strategies.active.Judge_Sovereign_V7_Trend_Fighter import Strategy_Judge_Sovereign_V7_Trend_Fighter
from src.strategies.active.Judge_Sovereign_Truth_Mining import Strategy_Judge_Truth_Mining

class Strategy_Chief_Justice(BaseAgent):
    """
    ⚖️ 👑 Chief Justice (The Sole Sovereign Validator)
    
    هذا هو القاضي الأوحد (The Chief Justice).
    يرتبط بالمنصة (Exchange) ويسأل المحققين (V6 للرينج، V7 للترند) عن آرائهم في الشارت.
    إذا تضاربت الآراء، يرفع الجلسة. إذا أجمعوا أو تحدث الخبير المختص، يصدر الحكم بالنيابة.
    """

    def __init__(self, bus):
        super().__init__(name="Judge_Chief_Justice", version="V1.0", bus=bus)
        # 1. تعيين المحققين في قاعة المحكمة
        self.investigator_v6_range = Strategy_Judge_Sovereign_V6_gates(bus=bus)
        self.investigator_v7_trend = Strategy_Judge_Sovereign_V7_Trend_Fighter(bus=bus)
        self.investigator_truth = Strategy_Judge_Truth_Mining(bus=bus)
        self.debugger = get_debugger()

    async def setup(self):
        # 2. تجهیز أدواتهم وملفاتهم (Indicators)
        await self.investigator_v6_range.setup()
        await self.investigator_v7_trend.setup()
        await self.investigator_truth.setup()
        self.logger.info("🏛️ Chief Justice Court is now IN SESSION. Investigators: V6, V7 & TRUTH.")

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        يستلم القاضي القضية، يمررها للمحققين، ثم يصدر الحكم السيادي.
        """
        # 1. سماع مرافعة المحققين
        verdict_v6 = await self.investigator_v6_range.get_verdict(symbol=symbol, my_pos=my_pos, **kwargs)
        verdict_v7 = await self.investigator_v7_trend.get_verdict(symbol=symbol, my_pos=my_pos, **kwargs)
        verdict_truth = await self.investigator_truth.get_verdict(symbol=symbol, my_pos=my_pos, **kwargs)
        
        # 2. استخراج مطالبهم (BUY, SELL, WAIT)
        action_v6 = verdict_v6.get("direction", "WAIT")
        action_v7 = verdict_v7.get("direction", "WAIT")
        action_truth = verdict_truth.get("direction", "WAIT")
        
        valid_actions = ["BUY", "SELL", "EXIT"]
        
        v6_active = action_v6 in valid_actions
        v7_active = action_v7 in valid_actions
        truth_active = action_truth in valid_actions

        # الحكم الافتراضي: رُفعت الجلسة (عدم اختصاص المحققين)
        final_verdict = {
            "direction": "WAIT", 
            "confidence": 0, 
            "comment": "⚖️ Court Closed: Investigators found no actionable setup.", 
            "is_sideways": True, 
            "is_exit": False
        }

        # الأولوية 0: الحقيقة الاستنتاجية (Truth Mining - The Ultimate Oracle)
        if truth_active:
            final_verdict = verdict_truth
            final_verdict["comment"] = f"🌌 [TRUTH MINER] {final_verdict.get('comment', '')}"
            return await self._format_verdict(final_verdict, symbol)

        # الأولوية 1: صراخ الطوارئ (الخروج الإجباري - EXIT)
        if action_v6 == "EXIT" or action_v7 == "EXIT":
            if action_v7 == "EXIT": final_verdict = verdict_v7
            else: final_verdict = verdict_v6
            
            final_verdict["comment"] = f"🚨 [EMERGENCY EXIT] {final_verdict.get('comment', '')}"
            return await self._format_verdict(final_verdict, symbol)

        # الأولوية 2: الإجماع المطلق (UNANIMOUS)
        if v6_active and v7_active:
             if action_v6 == action_v7: # إجماع تام بين محارب الترند ومحارب الرينج (نادر جداً ولكنه قوي)
                  final_verdict = verdict_v7 # يأخذ ثقة V7
                  final_verdict["comment"] = f"🤝 [UNANIMOUS V6 & V7] {final_verdict.get('comment', '')}"
             else:
                  # تضارب المصالح! القاضي يضرب بالمطرقة ويرفض الصفقة لحماية العرش
                  self.logger.warning(f"⚖️ Conflict in Court! V6 ({action_v6}) vs V7 ({action_v7}). Trade VETOED.")
                  final_verdict["comment"] = "🚫 Court Hung: Experts contradicted each other."
                  
        # الأولوية 3: المحقق V6 فقط (تخصصه)
        elif v6_active and not v7_active:
            final_verdict = verdict_v6
            final_verdict["comment"] = f"🕵️ [Inv: V6 Range] {final_verdict.get('comment', '')}"
            
        # الأولوية 4: المحقق V7 فقط (تخصصه)
        elif v7_active and not v6_active:
            final_verdict = verdict_v7
            final_verdict["comment"] = f"⚔️ [Inv: V7 Trend] {final_verdict.get('comment', '')}"
            
        # إرسال الحكم للـ Exchange
        return await self._format_verdict(final_verdict, symbol)

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        raw = {
            "direction": details.get("direction", "WAIT") if "direction" in details else details.get("action", "WAIT"),
            "confidence": details.get("confidence", 0),
            "comment": details.get("comment", "") if "comment" in details else details.get("reason", ""),
            "is_exit": details.get("is_exit", False),
            "is_sideways": details.get("is_sideways", False),
        }
        return await self.can_i_vote(raw, symbol)
