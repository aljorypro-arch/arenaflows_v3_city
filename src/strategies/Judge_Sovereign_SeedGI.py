from src.core.agent import BaseAgent

class Judge_Sovereign_SeedGI(BaseAgent):
    """
    قاضي البذرة السيادية: يطبق منطق الهجوم بناءً على 
    تحليل الاتجاه، محاولة المايكرو، وفشل الانعكاس (المصيدة).
    """
    
    async def setup(self):
        """تجهيز القاضي - تحديد الإطارات الزمنية المطلوبة"""
        self.required_timeframes = ["5m"]
    
    async def get_verdict(self, symbol: str, **kwargs) -> dict:

        # 1. الحصول على البيانات
        df = self.get_df()
        current_ts = df['timestamp'].iloc[-1] if df is not None and not df.empty else None
        
        if hasattr(current_ts, 'isoformat'):
            current_ts = current_ts.isoformat()
        else:
            current_ts = str(current_ts)
        
        if df is None or len(df) < 50:

            return {
                "direction": "WAIT",
                "confidence": 0,
                "comment": "Insufficient data for analysis"
            }
        
        # 2. تحليل الاتجاه (Trend Analysis)
        ema_20 = df['close'].ewm(span=20).mean().iloc[-1]
        ema_50 = df['close'].ewm(span=50).mean().iloc[-1]
        current_price = df['close'].iloc[-1]
        
        trend = "BULLISH" if ema_20 > ema_50 else "BEARISH"
        
        # 3. كشف محاولة المايكرو (Micro Attempt Detection)
        # نبحث عن شمعة صغيرة جداً (body < 0.3% من السعر)
        last_candle_body = abs(df['close'].iloc[-1] - df['open'].iloc[-1])
        micro_attempt = (last_candle_body / current_price) < 0.003
        
        # 4. كشف المصيدة (Trap Detection)
        # نبحث عن فشل في الانعكاس (السعر يعود للاتجاه الأصلي)
        prev_high = df['high'].iloc[-2]
        prev_low = df['low'].iloc[-2]
        trap = False
        
        if trend == "BULLISH" and current_price > prev_high:
            trap = True  # فشل محاولة البيع
        elif trend == "BEARISH" and current_price < prev_low:
            trap = True  # فشل محاولة الشراء
        
        # 🌱 منطق البذرة (The Seed)
        if micro_attempt and trap:
            if trend == "BULLISH":
                # تفعيل الهجوم الشرائي
                return {
                    "direction": "LONG", 
                    "confidence": 85, 
                    "comment": "🌱 SEED_ACTIVE: ATTACK_LONG (Micro attempt + Trap detected)",
                    "timestamp": current_ts.isoformat() if hasattr(current_ts, 'isoformat') else str(current_ts)
                }
            elif trend == "BEARISH":
                # تفعيل الهجوم البيعي
                return {
                    "direction": "SHORT", 
                    "confidence": 85, 
                    "comment": "🌱 SEED_ACTIVE: ATTACK_SHORT (Micro attempt + Trap detected)",
                    "timestamp": current_ts.isoformat() if hasattr(current_ts, 'isoformat') else str(current_ts)
                }
        
        # في حالة عدم اكتمال شروط البذرة
        return {
            "direction": "WAIT", 
            "confidence": 0, 
            "comment": "Neutral market state - Monitoring for Seed setup"
        }
