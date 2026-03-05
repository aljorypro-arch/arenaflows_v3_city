import os
import sys
import pandas as pd
from typing import Dict, Optional

# إضافة المسار الجذري
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary

class Judge_Sovereign_Truth_Mining:
    """
    🏛️ المستشار السيادي: Truth_Mining (The Sovereign Oracle)
    
    هذا المستشار لا يعتمد على التخمين، بل يعتمد على "الالتحام السيادي"
    المثبت إحصائياً في الخزينة الموحدة.
    
    القاعدة العليا: [V4 ZIGZAG_BULL] + [Uranus Order Block] + [Uranus FVG]
    """
    
    def __init__(self):
        self.engine_v4 = SwingMACD_Sovereign_V4()
        self.engine_uranus = UranusLibrary()
        self.version = "1.0.0_SOVEREIGN"
        self.name = "Truth_Mining"

    def analyze(self, df_15m: pd.DataFrame) -> Dict:
        """
        يقوم باستنطاق الحقيقة عبر دمج العقل والروح في شمعة واحدة.
        """
        if len(df_15m) < 50:
            return {"decision": "NEUTRAL", "reason": "Insufficient Data"}

        # 1. استنطاق العقل (V4)
        v4_output = self.engine_v4.calculate(df_15m, output_format='dataclass')
        ctx = v4_output.get('market_context')
        v4_state = ctx.state if ctx else "UNDEFINED"
        v4_strength = getattr(ctx, 'structure_strength', 0)

        # 2. استنطاق الروح (Uranus)
        # نقوم بمعالجة الشمعة الأخيرة في أورانوس
        # (أورانوس يحتاج معالجة تراكمية لآخر شمعة)
        uranus_findings = self.engine_uranus.process_candle(df_15m, len(df_15m)-1)
        
        active_zones = self.engine_uranus.active_zones
        ob_active = any(z.type.name == 'ORDER_BLOCK' and not z.mitigated for z in active_zones)
        fvg_active = any(z.type.name == 'FVG' and not z.mitigated for z in active_zones)
        
        # 3. ميزان القرار (The Sovereign Oracle Logic)
        score = 0
        reasons = []

        # قاعدة التلازم (ZIGZAG + OB + FVG)
        if v4_state == "ZIGZAG_BULL":
            score += 40
            reasons.append("V4_ZIGZAG_BULL")
            
            if ob_active:
                score += 30
                reasons.append("URANUS_ORDER_BLOCK_TOUCH")
                
            if fvg_active:
                score += 20
                reasons.append("URANUS_FVG_CONFLUENCE")

        # التحقق من القوة الهيكلية
        if v4_strength > 0.6:
            score += 10
            reasons.append(f"HIGH_V4_STRENGTH_{v4_strength:.2f}")

        # القرار النهائي
        decision = "NEUTRAL"
        if score >= 90:
            decision = "SOVEREIGN_BUY" # الالتحام السيادي الكامل
        elif score >= 70:
            decision = "STRONG_BUY"
            
        return {
            "advisor": self.name,
            "decision": decision,
            "score": score,
            "reasons": reasons,
            "v4_context": {
                "state": v4_state,
                "strength": v4_strength
            },
            "uranus_context": {
                "ob_present": ob_active,
                "fvg_present": fvg_active
            }
        }

if __name__ == "__main__":
    # تجربة سريعة (Sanity Check)
    print("🚀 Initializing Truth_Mining Advisor...")
    advisor = Judge_Sovereign_Truth_Mining()
    print(f"✅ Advisor Ready: {advisor.name} V{advisor.version}")
