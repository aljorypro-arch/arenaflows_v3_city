
import sys
import os
import uuid
import logging
import pandas as pd
import numpy as np
from datetime import datetime as dt
from typing import Dict, Any, List, Optional

# إلحاق مسار المشروع لضمان الاستيراد الصحيح
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.core.sovereign_judge import BaseSovereignJudge
from src.libraries.indicators.swingmacd.swingmacd_vector import SwingMACD_Vector

logger = logging.getLogger("ArenaFlows.Strategies.TheTrueValue")

class Judge_TheTrueValue(BaseSovereignJudge):
    """
    ⚔️ القاضي: TheTrueValue (القيمة الحقيقية)
    
    الفلسفة: تداول عدواني يعتمد على نقاط التحول (Swing Points) الحقيقية.
    المنطق: 
    1. مراقبة كسر الهاي/اللو لنقاط السوينغ خلال شمعتين تاليتين.
    2. حجم مركز متدرج (100% -> 75% -> 50%) بناءً على سرعة الكسر.
    3. انعكاس فوري (Instant Reversal) عند ظهور سوينغ معاكس.
    """

    async def setup(self) -> None:
        """تهيئة القاضي والمحرك الرقمي."""
        self.name = "TheTrueValue"
        self.engine = SwingMACD_Vector()
        self.required_timeframes = ['15m']
        self.lookback_period = 300
        
        # مستويات السيادة (Locked Entrance Targets)
        self.pending_long_trigger = None 
        self.pending_short_trigger = None
        
        # تتبع الفهارس لمنع تكرار المعالجة
        self.last_h_idx = -1
        self.last_l_idx = -1
        
        self.logger.console(f"🏛️ Judge TheTrueValue INITIALIZED (User-Drawing Sniper & Flip Mode)")

    def compute_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """حساب المؤشرات باستخدام المحرك المتجهي."""
        results = self.engine.calculate(df)
        return pd.DataFrame(results)

    async def get_verdict(self, symbol: str, **kwargs) -> Dict[str, Any]:
        """إصدار الحكم السيادي بناءً على منطقت القناص (القلب التلقائي)."""
        try:
            df_raw = self.get_df()
            if df_raw is None or len(df_raw) < self.lookback_period:
                return {"direction": "WAIT", "confidence": 0, "comment": "⚖️ جاري جمع البيانات التاريخية..."}

            df = self.compute_indicators(df_raw)
            current_candle = df.iloc[-1]
            current_price = current_candle['close']
            
            my_pos = kwargs.get('my_pos')
            in_long = my_pos and my_pos.get('side') == 'LONG'
            in_short = my_pos and my_pos.get('side') == 'SHORT'

            # 1. رصد السوينغات لتحديث الأهداف والقلب (Flip)
            swing_type = current_candle.get('swing_type')
            current_idx = len(df) - 1
            
            # --- منطق القلب الفوري عند القمة (High Swing -> Exit LONG + Open SHORT) ---
            if swing_type == 'High Swing' and current_idx > self.last_h_idx:
                self.last_h_idx = current_idx
                self.pending_short_trigger = float(current_candle['low']) # للاختراق القادم
                
                # إذا كنا LONG، نقلب SHORT فوراً (Exit + Entry)
                reason = "🎯 قلب سيادي (Auto-Flip): الوصول للقمة والتحول للهبوط"
                return {"direction": "SHORT", "confidence": 100, "size": 100, "comment": reason}

            # --- منطق القلب الفوري عند القاع (Low Swing -> Exit SHORT + Open LONG) ---
            elif swing_type == 'Low Swing' and current_idx > self.last_l_idx:
                self.last_l_idx = current_idx
                self.pending_long_trigger = float(current_candle['high']) # للاختراق القادم
                
                # إذا كنا SHORT، نقلب LONG فوراً
                reason = "🎯 قلب سيادي (Auto-Flip): الوصول للقاع والتحول للصعود"
                return {"direction": "LONG", "confidence": 100, "size": 100, "comment": reason}

            # --- منطق الدخول الاحتياطي (Breakout of Locked Targets) ---
            # في حال لم يقلب السعر عند الرأس، يدخل عند كسر المستوى
            if not in_long and self.pending_long_trigger:
                if current_price > self.pending_long_trigger:
                    trigger_val = self.pending_long_trigger
                    self.pending_long_trigger = None 
                    return {"direction": "LONG", "confidence": 100, "size": 100, "comment": f"🚀 اختراق تكميلي: السعر تجاوز {trigger_val}"}

            if not in_short and self.pending_short_trigger:
                if current_price < self.pending_short_trigger:
                    trigger_val = self.pending_short_trigger
                    self.pending_short_trigger = None
                    return {"direction": "SHORT", "confidence": 100, "size": 100, "comment": f"📉 كسر تكميلي: السعر كسر {trigger_val}"}

            return {"direction": "WAIT", "confidence": 0, "comment": "🧘 في انتظار الرأس القادم أو الاختراق..."}

        except Exception as e:
            self.logger.error(f"❌ خطأ في قاضي TheTrueValue: {e}")
            return {"direction": "WAIT", "confidence": 0, "comment": f"Error: {str(e)}"}

    def _calculate_size(self, bars_passed: int) -> float:
        """حساب حجم المركز بناءً على سرعة الكسر."""
        if bars_passed <= 2:
            return 100.0  # حجم كامل (20% من الرأسمال)
        elif bars_passed == 3:
            return 75.0   # 75% من الحجم الأساسي
        elif bars_passed == 4:
            return 50.0   # 50% من الحجم الأساسي
        return 0.0

