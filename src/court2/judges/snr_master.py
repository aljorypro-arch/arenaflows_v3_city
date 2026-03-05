# src/court2/judges/snr_master.py
import pandas as pd
import numpy as np
import logging
from typing import List, Dict, Any
from .base import Judge
from ..types import JudgeVote, MarketVector
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4

logger = logging.getLogger("ArenaFlows.Judge.SnR_Master")

class Judge_SnR_Master(Judge):
    """
    قاضي المناطق السيادية (Judge_SnR_Master)
    يستخدم الذاكرة التصويرية (350 شمعة) لرصد مناطق الدعم والمقاومة الجوهرية.
    """
    def __init__(self, weight: float = 3.0, sensitivity: float = 0.002):
        self.id = "Judge_SnR_Master"
        self.name = self.id
        self.weight = weight
        self.sensitivity = sensitivity # الحساسية لدمج المناطق (0.2%)
        self.engine = SwingMACD_Sovereign_V4()
        self.zones = [] # الذاكرة التصويرية للمناطق

    def _discover_zones(self, df: pd.DataFrame):
        """رصد المناطق من خلال القمم والقيعان التاريخية"""
        if df is None or len(df) < 50: return []
        
        # استخدام SwingMACD لرصد السوينقات
        results = self.engine.calculate(df.tail(350), output_format="dataclass")
        # بدلاً من تحليل السوينقات يدوياً، سنستخدم الارتدادات السعرية الواضحة
        pivots = []
        
        # رصد القمم والقيعان البسيطة (Fractals)
        for i in range(5, len(df)-5):
            # قمة
            if df['high'].iloc[i] == df['high'].iloc[i-5:i+6].max():
                pivots.append({"price": df['high'].iloc[i], "type": "RESISTANCE"})
            # قاع
            if df['low'].iloc[i] == df['low'].iloc[i-5:i+6].min():
                pivots.append({"price": df['low'].iloc[i], "type": "SUPPORT"})
        
        # تجميع المناطق القريبة (Clustering)
        clusters = []
        for p in pivots:
            found = False
            for c in clusters:
                if abs(p['price'] - c['price']) / c['price'] < self.sensitivity:
                    c['touches'] += 1
                    c['price'] = (c['price'] + p['price']) / 2 # تحديث متوسط المنطقة
                    found = True
                    break
            if not found:
                clusters.append({"price": p['price'], "type": p['type'], "touches": 1})
        
        # فرز المناطق بالأكثر تأثيراً
        return sorted(clusters, key=lambda x: x['touches'], reverse=True)

    async def vote(self, market: MarketVector) -> JudgeVote:
        df = getattr(market, "df", None)
        if df is None or df.empty:
            raw_candles = getattr(market, "candles", [])
            if raw_candles: df = pd.DataFrame(raw_candles)
            else: return JudgeVote(self.id, "WAIT", 0.0, 0.0, "MISSING_DATA")

        current_price = df['close'].iloc[-1]
        self.zones = self._discover_zones(df)
        
        decision = "WAIT"
        confidence = 0.0
        justification = "No significant zones nearby."

        # التحقق من القرب من منطقة
        for zone in self.zones:
            diff = (current_price - zone['price']) / zone['price']
            
            # حالة الدعم (قريب من قاع تاريخي)
            if abs(diff) < self.sensitivity and zone['type'] == "SUPPORT":
                decision = "BUY"
                confidence = 0.7 + (min(zone['touches'], 5) / 20.0)
                justification = f"Approaching Strong Support @ {zone['price']:.2f} (Touches: {zone['touches']})"
                break
            
            # حالة المقاومة (قريب من قمة تاريخية)
            elif abs(diff) < self.sensitivity and zone['type'] == "RESISTANCE":
                decision = "SELL"
                confidence = 0.7 + (min(zone['touches'], 5) / 20.0)
                justification = f"Approaching Strong Resistance @ {zone['price']:.2f} (Touches: {zone['touches']})"
                break

        return JudgeVote(
            judge_id=self.id,
            decision=decision,
            confidence=confidence,
            weight=self.weight,
            justification=justification
        )
