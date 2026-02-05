from typing import Any, Dict, Optional
import pandas as pd
import pandas_ta as ta
from src.core.agent import BaseAgent

class Judge_Sovereign_Lite(BaseAgent):
    """
    ⚖️ Judge Sovereign Lite (v0.1)
    -----------------------------
    قاضي سيادي خفيف مخصص لصيد الارتدادات في الاتجاهات الواضحة.
    الإصدار 0.1: يركز على صفقات الشراء (Long) فقط.
    
    القواعد التحكيمية:
    1. فلتر التذبذب (Chop Filter): منع التداول إذا كان ADX < 18.
    2. الاتجاه (Trend): شرط EMA50 > EMA200.
    3. الدخول (Pullback): السعر لمس EMA50 ثم أغلق فوقه.
    """

    async def setup(self) -> None:
        """تهيئة القاضي وتحديد الفريمات المطلوبة."""
        self.ema_fast = 50
        self.ema_slow = 200
        self.adx_len = 14
        self.adx_threshold = 18
        self.r_multiplier = 1.5
        
        # الفريم المعتمد للاختبار
        self.required_timeframes = ['15m']
        self.logger.info(f"[Lite Judge] ⚖️ Sovereign Lite Active | ADX TH: {self.adx_threshold}")

    async def get_verdict(self, symbol: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        إصدار الحكم القضائي بناءً على معطيات السوق الحالية.
        
        Args:
            symbol (str): رمز الزوج المراد تداوله.
            
        Returns:
            Dict: يحتوي على (القرار، الثقة، التعليق، والمصدر).
        """
        try:
            df = self.get_df()
            if df is None or len(df) < self.ema_slow + 5:
                return await self.can_i_vote({
                    'direction': 'WAIT', 
                    'confidence': 0,
                    'comment': '🔍 Lite: Scanning... (Insufficient data)'
                }, symbol)

            # 1. حساب المؤشرات (Indicators)
            # تم إضافة المؤشرات لـ DataFrame لسهولة استخراج القيم الحالية والسابقة
            df["ema_fast"] = ta.ema(df["close"], length=self.ema_fast)
            df["ema_slow"] = ta.ema(df["close"], length=self.ema_slow)
            adx_df = ta.adx(df["high"], df["low"], df["close"], length=self.adx_len)
            df["adx"] = adx_df[f"ADX_{self.adx_len}"]

            # القيم الحالية (Row i)
            curr = df.iloc[-1]
            # القيم السابقة (Row i-1)
            prev = df.iloc[-2]

            # 2. فلتر التذبذب (Chop Filter)
            if curr["adx"] < self.adx_threshold:
                return await self.can_i_vote({
                    'direction': 'WAIT',
                    'confidence': 10,
                    'comment': f'🛑 LITE_BLOCK: Low Volatility (ADX: {curr["adx"]:.1f})',
                    'source': 'LITE'
                }, symbol)

            # 3. حكم الاتجاه (Trend Judge)
            is_bullish = curr["ema_fast"] > curr["ema_slow"]
            
            if not is_bullish:
                return await self.can_i_vote({
                    'direction': 'WAIT',
                    'confidence': 20,
                    'comment': '📉 LITE_WAIT: Bearish Trend (LITE trades Long only)',
                    'source': 'LITE'
                }, symbol)

            # 4. منطق الدخول (Pullback Entry)
            # السعر لمس EMA50 في الشمعة السابقة (أو أغلق تحته)
            touched_ema = (prev["low"] <= prev["ema_fast"]) or (prev["close"] <= prev["ema_fast"])
            # السعر أغلق فوق EMA50 في الشمعة الحالية
            close_above = curr["close"] > curr["ema_fast"]

            if touched_ema and close_above:
                # حساب المخاطرة والعائد (Risk/Reward)
                entry_price = curr["close"]
                stop_loss = prev["low"]
                risk = entry_price - stop_loss
                
                if risk > 0:
                    tp_price = entry_price + (self.r_multiplier * risk)
                    
                    return await self.can_i_vote({
                        'direction': 'BUY',
                        'confidence': 85,
                        'comment': f'🏹 LITE_ATTACK: Pullback to EMA50 | TP: {tp_price:.2f} | SL: {stop_loss:.2f}',
                        'source': 'LITE',
                        'sl': stop_loss,
                        'tp': tp_price
                    }, symbol)

            # الوضع الافتراضي
            return await self.can_i_vote({
                'direction': 'WAIT',
                'confidence': 40,
                'comment': '🔍 LITE: Monitoring for Pullback Entry',
                'source': 'LITE'
            }, symbol)

        except Exception as e:
            self.logger.error(f"Lite Judge Error: {e}")
            return await self.can_i_vote({
                'direction': 'WAIT', 
                'comment': f'⚠️ Lite System Error: {str(e)}'
            }, symbol)
