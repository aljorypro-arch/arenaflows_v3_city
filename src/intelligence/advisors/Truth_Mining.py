import os
import sys
import pandas as pd
import json
import logging
from typing import Dict, Optional, Any, List
from datetime import datetime, timedelta

# إضافة المسار الجذري
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary
from src.court2.data_warehouse import warehouse
from src.data.data_vault import DataVault

class TruthMiningOracle:
    """
    🌌 الأوراكل السيادي (The Sovereign Oracle) - نسخة الاستخبارات الخارجية
    """
    
    def __init__(self):
        self.engine_v4 = SwingMACD_Sovereign_V4()
        self.engine_uranus = UranusLibrary()
        self.vault = DataVault()
        self.name = "Truth_Mining_Oracle"
        self.stats_path = os.path.join(project_root, "data", "validity_test", "cache", "statistical_knowledge.json")
        self.stats_data = self._load_stats()
        
        # 🛡️ نظام إدارة البعثات (Mission Control)
        self.active_missions: Dict[str, Dict] = {} 

    def _load_stats(self) -> Dict:
        if os.path.exists(self.stats_path):
            with open(self.stats_path, 'r') as f:
                return json.load(f)
        return {"golden_gate_success_rate": 0.80}

    def start_mission(self, symbol: str, hours: int = 5):
        """إطلاق بعثة سيادية جديدة لمراقبة عملة محددة (محلية أو خارجية)"""
        expiry = datetime.now() + timedelta(hours=hours)
        self.active_missions[symbol] = {
            "start_time": datetime.now(),
            "expiry_time": expiry,
            "hours": hours,
            "status": "WATCHING"
        }
        return f"🚀 [MISSION STARTED] {symbol} تحت المراقبة السيادية لمدة {hours} ساعات."

    def get_truth(self, symbol: str = "BTCUSDT", df_15m: Optional[pd.DataFrame] = None, ind_results: Optional[Dict] = None, lookback_hours: int = 24) -> Dict:
        """يستخرج الحقيقة مع القدرة على جلب البيانات الخارجية إذا لزم الأمر"""
        
        # 1. تأمين البيانات (Data Fetching)
        if df_15m is None:
            df_15m = warehouse.get_df(symbol, "15m")
            # إذا لم تكن في المستودع، اسحبها من الخزينة الخارجية (DataVault)
            if df_15m.empty:
                df_15m = self.vault.get_data(symbol, "15m")
        
        if df_15m is None or len(df_15m) < 50:
            return {"decision": "WAIT", "reason": f"Insufficient Data for {symbol}"}

        # 2. الحاضر (The Snap)
        # إذا كانت البيانات خارجية، لن نجد ind_results جاهزة، وسنحسبها ذاتياً
        current_snap = self._calculate_snap_truth(df_15m, ind_results)
        current_snap["symbol"] = symbol
        
        # 3. التاريخ القريب (The Judgment)
        past_gate = self._find_last_gate_in_warehouse(symbol, lookback_hours)
        
        # 4. تحديث البعثة (Mission Update)
        mission_report = self._check_mission_status(symbol, current_snap, past_gate)
        if mission_report:
            current_snap["mission_report"] = mission_report

        # 5. صياغة التقرير الإحصائي
        rate = self.stats_data.get("golden_gate_success_rate", 0.8) * 100
        if current_snap["decision"] == "GOLDEN_GATE_OPEN":
            current_snap["narrative"] = f"🏛️ الحقيقة المطلقة: بوابة الذهب لـ {symbol} مفتوحة الآن! (نسبة نجاح: {rate}%)."
        elif past_gate:
            gate_time = past_gate["timestamp"]
            gate_price = past_gate["price"]
            hours_ago = (df_15m.index[-1] - gate_time).total_seconds() / 3600
            opportunity = "CATCHABLE" if df_15m['close'].iloc[-1] <= gate_price * 1.005 else "MISSED"
            current_snap["narrative"] = self._generate_memory_narrative(current_snap, past_gate, hours_ago, opportunity)
        else:
            current_snap["narrative"] = f"📡 استنطاق هادئ: لا بوابات لـ {symbol}. الحالة: {current_snap['v4_state']}."

        return current_snap

    def _calculate_snap_truth(self, df: pd.DataFrame, ind_results: Optional[Dict]) -> Dict:
        """حساب الحقيقة (مع دعم الحساب الذاتي للعملات الخارجية)"""
        if ind_results and "market_context" in ind_results:
            ctx = ind_results["market_context"]
        else:
            v4_calc = self.engine_v4.calculate(df, output_format='dataclass')
            ctx = v4_calc.get('market_context')

        v4_state = ctx.state if ctx else "UNDEFINED"
        v4_strength = getattr(ctx, 'structure_strength', 0) if ctx else 0

        if ind_results and "uranus_active_zones" in ind_results:
            active_zones = ind_results["uranus_active_zones"]
        else:
            self.engine_uranus.active_zones = [] 
            # معالجة الشموع التاريخية لأغراض العثور على أحدث المناطق النشطة
            for i in range(max(0, len(df)-20), len(df)):
                self.engine_uranus.process_candle(df, i)
            active_zones = self.engine_uranus.active_zones

        ob_active = any(z.type.name == 'ORDER_BLOCK' and not z.mitigated for z in active_zones)
        fvg_active = any(z.type.name == 'FVG' and not z.mitigated for z in active_zones)

        score = self._calculate_score(v4_state, ob_active, fvg_active, v4_strength)
        decision = "NEUTRAL"
        if score >= 90: decision = "GOLDEN_GATE_OPEN"

        return {
            "timestamp": df.index[-1],
            "price": df['close'].iloc[-1],
            "decision": decision,
            "truth_score": score,
            "v4_state": v4_state,
            "uranus_ob": ob_active,
            "uranus_fvg": fvg_active
        }

    def _calculate_score(self, v4_state, ob, fvg, strength) -> int:
        score = 0
        if v4_state == "ZIGZAG_BULL": score += 40
        if ob: score += 30
        if fvg: score += 20
        if strength > 0.6: score += 10
        return score

    def _find_last_gate_in_warehouse(self, symbol: str, hours: int) -> Optional[Dict]:
        events = warehouse.get_events(symbol, "truth_gate", limit=10)
        if events:
            # فلترة الأحداث ضمن النطاق الزمني
            cutoff = datetime.now() - timedelta(hours=hours)
            events = [e for e in events if e.timestamp >= cutoff]
            if events:
                last_ev = events[-1]
                return {"timestamp": last_ev.timestamp, "price": last_ev.price}
        return None

    def _check_mission_status(self, symbol: str, snap: Dict, past_gate: Optional[Dict]) -> Optional[str]:
        if symbol not in self.active_missions:
            return None
        
        mission = self.active_missions[symbol]
        if datetime.now() > mission["expiry_time"]:
            del self.active_missions[symbol]
            return f"⌛ [MISSION EXPIRED] مهمة مراقبة {symbol} انتهت دون بوابات."
        
        if snap["decision"] == "GOLDEN_GATE_OPEN":
            del self.active_missions[symbol]
            return f"🚨 [MISSION ACCOMPLISHED] فُتحت البوابة لـ {symbol} الآن!"

        if past_gate and past_gate["timestamp"] > mission["start_time"]:
            del self.active_missions[symbol]
            return f"📡 [MISSION ALERT] فُتحت بوابة لـ {symbol} أثناء المهمة."

        return f"👀 [WATCHING] مهمة {symbol} مستمرة.. (استطلاع خارجي مفعل)"

    def _generate_memory_narrative(self, current, past, hours_ago, status) -> str:
        rate = self.stats_data.get("golden_gate_success_rate", 0.8) * 100
        if status == "CATCHABLE":
            return (f"📡 ذاكرة الحقيقة: فُتحت بوابة ذهبية لـ {current['symbol']} قبل {hours_ago:.1f} ساعة. "
                    f"القطار متاح عند {current['price']:.1f}. نسبة النجاح الإحصائية {rate}%.")
        return f"⏳ استنطاق الزمن: آخر بوابة كانت لـ {current['symbol']} قبل {hours_ago:.1f} ساعة."

if __name__ == "__main__":
    oracle = TruthMiningOracle()
    print(oracle.get_truth(symbol="BTCUSDT"))
