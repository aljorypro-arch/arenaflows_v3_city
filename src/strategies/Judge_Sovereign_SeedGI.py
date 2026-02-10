import pandas as pd
import numpy as np
from src.core.sovereign_judge import BaseSovereignJudge

class Judge_Sovereign_SeedGI(BaseSovereignJudge):
    """
    قاضي البذرة السيادية (Sovereign Seed Judge):
    تمت ترقيته ليعمل عبر القالب السيادي الموحد (Framework V2).
    """
    
    async def setup(self):
        """تجهيز القاضي - الإطارات الزمنية الـ 15 دقيقة هي المعيار"""
        self.required_timeframes = ["15m"]

    def compute_custom_indicators(self, df: pd.DataFrame):
        """
        🚀 حساب المؤشرات المتخصصة للبذرة السيادية بنظام Vectorized.
        """
        # 1. الاتجاه (Trend) - محسوب أصلاً في الـ Base كـ ema_20 و ema_50
        df['trend'] = np.where(df['ema_20'] > df['ema_50'], "BULLISH", "BEARISH")
        
        # 2. كشف محاولة المايكرو (Micro Attempt)
        df['candle_body_pct'] = (df['close'] - df['open']).abs() / df['close']
        df['is_micro'] = df['candle_body_pct'] < 0.003
        
        # 3. كشف المصيدة (Trap Detection)
        df['prev_high'] = df['high'].shift(1)
        df['prev_low'] = df['low'].shift(1)
        
        long_trap = (df['trend'] == "BULLISH") & (df['close'] > df['prev_high'])
        short_trap = (df['trend'] == "BEARISH") & (df['close'] < df['prev_low'])
        df['is_trap'] = long_trap | short_trap

    def calculate_live_indicators(self, df: pd.DataFrame) -> dict:
        """
        توفير المؤشرات لوضع الـ Live (الحساب اللحظي).
        """
        # جلب المؤشرات الأساسية من الـ Base
        indicators = super().calculate_live_indicators(df)
        
        # إضافة المنطق الخاص بالبذرة
        indicators['trend'] = "BULLISH" if indicators['ema_20'] > indicators['ema_50'] else "BEARISH"
        
        last_candle_body = abs(indicators['close'] - indicators['open'])
        indicators['is_micro'] = (last_candle_body / indicators['close']) < 0.003
        
        prev_high = df['high'].iloc[-2]
        prev_low = df['low'].iloc[-2]
        
        indicators['is_trap'] = (indicators['trend'] == "BULLISH" and indicators['close'] > prev_high) or \
                                 (indicators['trend'] == "BEARISH" and indicators['close'] < prev_low)
        
        return indicators

    async def get_verdict(self, symbol: str, **kwargs) -> dict:
        """
        إصدار الحكم بالاعتماد على بيانات القالب الموحد.
        """
        # جلب كل المؤشرات (سواء محسوبة مسبقاً أو حية)
        ind = self.get_current_indicators(symbol)
        
        if not ind or len(self.get_df()) < 50:
            return {"direction": "WAIT", "confidence": 0, "comment": "Initializing..."}

        # استخراج المتغيرات لسهولة القراءة
        trend = ind.get('trend')
        is_micro = ind.get('is_micro')
        is_trap = ind.get('is_trap')
        ts = ind.get('timestamp') # أو التوقيت من الـ DataFrame

        # 🌱 منطق البذرة (The Seed)
        if is_micro and is_trap:
            direction = "LONG" if trend == "BULLISH" else "SHORT"
            return {
                "direction": direction, 
                "confidence": 85, 
                "comment": f"🌱 SEED_ACTIVE: ATTACK_{direction} (Framework V2)",
                "timestamp": str(ts)
            }
        
        return {
            "direction": "WAIT", 
            "confidence": 0, 
            "comment": "Neutral market state"
        }
