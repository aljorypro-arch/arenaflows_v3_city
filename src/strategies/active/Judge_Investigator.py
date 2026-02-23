import os
import json
import sys
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

# ضبط المسار للوصول للقالب السيادي
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if project_root not in sys.path:
    sys.path.append(project_root)

try:
    from src.core.sovereign_judge import BaseSovereignJudge
    from Market_Investigator_Agent.investigator_brain import InvestigatorBrain
except ImportError:
    # Fallback if structure differs
    import sys
    sys.path.append(os.path.join(project_root, "Market_Investigator_Agent"))
    from investigator_brain import InvestigatorBrain
    from src.core.sovereign_judge import BaseSovereignJudge

class Judge_Investigator(BaseSovereignJudge):
    """
    🏛️ القاضي الاستخباراتي (Judge Investigator) 🏛️
    
    مهمته: استشارة InvestigatorBrain لإصدار حكم ذكي بناءً على البيانات اللحظية.
    """
    
    async def setup(self) -> None:
        """إعداد القاضي وتجهيز عقل المحقق"""
        self.brain = InvestigatorBrain()
        self.logger.info("🏛️ Judge Investigator INITIALIZED | Real-Time Intelligence Enabled")

    def compute_custom_indicators(self, df):
        return df

    async def get_verdict(self, symbol: str, **kwargs) -> Dict[str, Any]:
        """
        استشارة عقل المحقق وإصدار حكم (WAIT - LONG - SHORT)
        """
        try:
            # 1. تجهيز بيانات السياق اللحظية (من الـ kwargs أو الـ DataFrame)
            df = kwargs.get("df")
            current_price = 0
            if df is not None and not df.empty:
                current_price = df['close'].iloc[-1]
            
            # محاكاة سياق الحدث للتحقيق
            context = {
                "trigger_event": {
                    "type": "SIMULATED_PROBE",
                    "direction": "NEUTRAL",
                    "change_percent": 0,
                    "detected_at": datetime.utcnow().isoformat()
                },
                "market_context": {
                    "symbol": symbol,
                    "current_price": current_price,
                    "volume_24h": "N/A"
                },
                "funding_data": {"lastFundingRate": "N/A"}
            }

            # 2. الاستعلام من عقل المحقق (التحقيق اللحظي)
            self.logger.info(f"🧠 Judge Investigator: Consulting Brain for {symbol}...")
            response = await self.brain.live_investigate(context)

            # 3. معالجة الحكم
            verdict = str(getattr(response, 'verdict', 'WAIT'))
            confidence = float(getattr(response, 'confidence', 60))
            reasoning = str(getattr(response, 'reasoning', 'No reasoning provided.'))

            # تحويل المسميات لتطابق المحرك (BUY -> LONG, SELL -> SHORT)
            if verdict == "BUY": verdict = "LONG"
            if verdict == "SELL": verdict = "SHORT"
            if verdict not in ["LONG", "SHORT", "WAIT"]: verdict = "WAIT"

            # 4. إصدار الحكم القضائي الرسمي بالصيغة المطلوبة
            return {
                "direction": verdict,
                "confidence": confidence / 100.0 if confidence > 1 else confidence,
                "comment": f"🕵️ Investigation: {reasoning}"
            }

        except Exception as e:
            self.logger.error(f"Investigator Judge Error: {e}")
            return {"direction": "WAIT", "confidence": 0, "comment": f"Intelligence Failure: {str(e)}"}

        except Exception as e:
            self.logger.error(f"Investigator Judge Error: {e}")
            return {"direction": "WAIT", "confidence": 0, "comment": f"Intelligence Failure: {str(e)}"}
