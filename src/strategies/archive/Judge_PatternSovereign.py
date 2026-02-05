import asyncio
import pandas_ta as ta
import numpy as np
import os
from datetime import datetime
from typing import Any, Dict, Optional, List
from src.core.agent import BaseAgent
# نستخدم النسخة المعتمدة v11 كما طلب المستخدم
from src.libraries.indicators.swingmacd.swingmacd_v11 import SwingMACD_v11

class Judge_PatternSovereign(BaseAgent):
    """
    ⚔️ Judge PatternSovereign (The Chart Master)
    --------------------------------------------------
    تطبيق مباشر لمنطق "Breakout & Retest" الموجود في الصورة المرفقة.
    يعتمد على SwingMACD_v11 لتحديد السياق، ويطبق النمط الهندسي بدقة.

    الخوارزمية (Algorithm):
    1. تحديد القمم والقيعان السابقة (Key Levels) باستخدام SwingMACD.
    2. انتظار اختراق حقيقي (Breakout) بقوة.
    3. انتظار إعادة اختبار المستوى المكسور (Retest - The Kiss).
    4. الدخول مع تأكيد الاتجاه من SwingMACD.
    """

    async def setup(self) -> None:
        """
        تهيئة الوكيل واشتراكاته.
        """
        self.vars: Dict[str, Any] = {}
        # نحتاج فريم صغير للدقة في الـ Retest، وفريم أكبر للسياق (يمكن إضافته مستقبلاً)
        self.required_timeframes: List[str] = ['5m']
        self.logger.info(f'[Judge_PatternSovereign] جاهز لتطبيق القانون الهندسي.')

    async def get_verdict(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        إصدار الحكم بناءً على النماذج الفنية.
        """
        try:
            # 1. جلب البيانات
            df = self.get_df()
            if df is None or len(df) < 100:
                return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. تحليل السياق باستخدام SwingMACD v11 (المرجعية السيادية)
            sm = SwingMACD_v11()
            results = sm.calculate(df)
            
            if not results:
                return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'SwingMACD Error'}, symbol)

            current_ctx = results[-1].get("market_state", {})
            market_intent = current_ctx.get("market_intent", "UNKNOWN")
            trend = current_ctx.get("trend", "UNKNOWN")

            # 3. استخراج البيانات الحالية
            curr_close = df['close'].iloc[-1]
            curr_low = df['low'].iloc[-1]
            curr_high = df['high'].iloc[-1]
            prev_close = df['close'].iloc[-2]

            # 4. البحث عن المستويات المفتاحية (Key Levels)
            # نبحث عن آخر قمة أو قاع مؤكد تم اختراقه
            # SwingMACD يخزن القمم والقيعان في swing_type
            
            last_resistance = None
            last_support = None
            
            # نعود للوراء للبحث عن آخر Swing High و Swing Low
            # نتجاهل الـ 10 شمعات الأخيرة لنضمن أننا لا نستخدم قمة تتشكل الآن، بل قمة سابقة
            for i in range(len(results) - 5, len(results) - 100, -1):
                item = results[i]
                if item['swing_type'] == "High Swing":
                    if last_resistance is None: last_resistance = item['price_at_swing']
                elif item['swing_type'] == "Low Swing":
                    if last_support is None: last_support = item['price_at_swing']
                
                if last_resistance and last_support:
                    break

            verdict = {
                'direction': 'WAIT',
                'confidence': 0.0,
                'comment': f"Market: {market_intent} | Trend: {trend}",
                'source': 'PATTERN_BREAKOUT'
            }

            if not last_resistance or not last_support:
                 return await self.can_i_vote(verdict, symbol)

            # 5. منطق النمط (The Logic from the Image)
            
            # --- سيناريو الشراء (LONG) ---
            # 1. الاتجاه صاعد أو تحول (Sovereign Context)
            # 2. السعر الحالي أعلى من المقاومة السابقة (Breakout حدث بالفعل)
            # 3. السعر الأدنى الحالي يلمس المقاومة السابقة (Retest)
            
            is_bullish_ctx = trend == "BULLISH" or market_intent in ["TRANSITION", "TREND_CONTINUATION"]
            
            # شرط الاختراق: الإغلاق الحالي (أو السابق) فوق المقاومة
            # شرط إعادة الاختبار: الذيل السفلي يلمس المنطقة (بنسبة سماح 0.2%)
            
            tolerance = 0.002 # 0.2% سماحية
            
            # هل نحن فوق المقاومة السابقة؟
            breakout_long = curr_close > last_resistance
            # هل أعدنا الاختبار؟ (القاع قريب من المقاومة السابقة)
            retest_long = abs(curr_low - last_resistance) / last_resistance <= tolerance
            
            if is_bullish_ctx and breakout_long and retest_long:
                verdict['direction'] = "LONG"
                verdict['confidence'] = 0.90
                verdict['comment'] = f"🚀 Breakout & Retest Confirm: Res @ {last_resistance:.2f}"

            # --- سيناريو البيع (SHORT) ---
            is_bearish_ctx = trend == "BEARISH" or market_intent in ["TRANSITION", "TREND_CONTINUATION"]
            
            # هل نحن تحت الدعم السابق؟
            breakout_short = curr_close < last_support
            # هل أعدنا الاختبار؟ (القمة قريبة من الدعم السابق)
            retest_short = abs(curr_high - last_support) / last_support <= tolerance
            
            if is_bearish_ctx and breakout_short and retest_short:
                verdict['direction'] = "SHORT"
                verdict['confidence'] = 0.90
                verdict['comment'] = f"🔻 Breakout & Retest Confirm: Supp @ {last_support:.2f}"

            # 6. تمرير الحكم عبر الفلتر السيادي
            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Error in Judge_PatternSovereign: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
