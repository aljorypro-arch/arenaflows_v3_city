import os
import sys
import pandas as pd
from typing import Dict, Any, Optional
from src.core.agent import BaseAgent
from src.intelligence.advisors.Truth_Mining import TruthMiningOracle
from src.court2.event_types import CourtEvent, EventType
from src.court2.data_warehouse import warehouse

class Strategy_Judge_Truth_Mining(BaseAgent):
    """
    ⚔️ 👑 Judge Sovereign Truth Mining (The Official Child)
    
    هذا هو "الابن الاستراتيجي" الذي يخدم في قاعة المحكمة العليا.
    يستقبل البيانات الجاهزة من الخارج (Chief Justice) ويطبق عليها
    القاعدة الذهبية للحقيقة الإحصائية دون تكرار الحسابات.
    """

    def __init__(self, bus):
        super().__init__(name="Judge_Sovereign_Truth_Mining", version="V1.0", bus=bus)
        self.oracle = TruthMiningOracle()

    async def setup(self):
        self.logger.info("🏛️ Judge Truth Mining is sworn in and ready to serve.")

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        يستلم مرافعة القاضي الأوحد ويحللها من منظور الحقيقة الإحصائية.
        """
        symbol = symbol or "BTCUSDT"
        from src.court2.data_warehouse import warehouse
        df = warehouse.get_df(symbol, "15m")

        if df is None or len(df) < 50:
            return await self._format_verdict({"action": "HOLD", "reason": "Gathering Truth..."}, symbol)

        # ⚡ كفاءة سيادية: استلام النتائج الجاهزة
        ind_results = kwargs.get("ind_results")
        if not ind_results:
            return await self._format_verdict({"action": "HOLD", "reason": "Missing Data for Truth Analysis"}, symbol)

        # استنطاق الأوراكل باستخدام البيانات الممررة فقط
        truth_report = self.oracle.get_truth(df, ind_results=ind_results)
        
        decision = truth_report.get("decision", "NEUTRAL")
        score = truth_report.get("truth_score", 0)
        
        action = "WAIT"
        if decision == "GOLDEN_GATE_OPEN":
            action = "BUY"
            # 🏛️ أرشفة الحقيقة في مستودع البيانات لتمكين الأوراكل من سرقتها
            warehouse.add_event(CourtEvent(
                event_type=EventType.TRUTH_GATE,
                symbol=symbol,
                timestamp=df.index[-1],
                price=df['close'].iloc[-1],
                metadata={"truth_score": score, "v4_state": truth_report.get("v4_state")},
                detector_name=self.name
            ))
        elif decision == "PROBABLE_GATE":
            action = "BUY" # أو "WAIT" بناءً على الرغبة السيادية

        return await self._format_verdict({
            "action": action,
            "confidence": score / 100.0,
            "reason": truth_report.get("narrative", "Scanning Truth Vault...")
        }, symbol)

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        raw = {
            "direction": details.get("action", "WAIT"),
            "confidence": details.get("confidence", 0),
            "comment": details.get("reason", ""),
            "is_exit": details.get("is_exit", False),
            "is_sideways": False,
        }
        return await self.can_i_vote(raw, symbol)
