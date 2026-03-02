# ==============================================================================
# 🛡️🔒 SOVEREIGN SEAL — محمي بموجب المرسوم السيادي
# ==============================================================================
# الملف    : ICTTimeJudge.py
# الحالة   : 🧪 MATHEMATICAL PROXY — مستنسخ من رؤية الذكاء الاصطناعي لفترات ICT
# الإصدار  : V1.0
# ------------------------------------------------------------------------------
# ⚠️  القاضي الرياضي السريع:
#     - لا يعتمد على المؤشرات الفنية، بل يعتمد على "وقت الشمعة" وسعرها 
#       مقارنة بسعر افتتاح منتصف الليل (Midnight Open).
#     - مستخلص من تحليل Ollama (Knowledge Distillation) ليعمل في الفلاش باك بأجزاء الملي ثانية.
# ==============================================================================

import pandas as pd
from typing import Dict, Any
from src.core.agent import BaseAgent

class Strategy_ICTTimeJudge_v2(BaseAgent):
    """
    ⚔️ 🕒 ICT Time Judge (Mathematical Proxy) - V2
    
    قاضي زمني بحت يعمل بقواعد ICT المستخلصة من الذكاء الاصطناعي:
    - يراقب جلسات التداول (New York / London).
    - V2: يدمج فلترة المسار الهابط (RSI) وإيقاف الخسارة السريع للمسار العرضي.
    """
    
    async def setup(self):
        self.vars = {
            "london_start": 9.0,
            "london_end": 12.5,   # 12:30 PM
            "ny_start": 12.0,
            "ny_end": 15.0        # 15:00 PM (3:00 PM)
        }
        self.required_timeframes = ['15m']
        self.logger.info(f'[ICTTimeJudge] 🕒 تم تفعيل قاضي الوقت الرياضي بنجاح.')

    def _get_time_factor(self, current_time: pd.Timestamp) -> bool:
        """
        Validates the temporal entry rules mathematically based on ICT windows.
        """
        time_float = current_time.hour + (current_time.minute / 60.0)
        
        in_london = self.vars["london_start"] <= time_float <= self.vars["london_end"]
        in_ny = self.vars["ny_start"] <= time_float <= self.vars["ny_end"]
        
        return in_london or in_ny

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        """
        Mathematical Proxy Decision Logic.
        """
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        symbol = symbol or "BTCUSDT"
        
        from src.court2.data_warehouse import warehouse
        df = warehouse.get_df(symbol, "15m")
        
        if df is None or df.empty:
            return await self._format_verdict({
                "action": "WAIT", 
                "reason": "لا توجد بيانات كافية (Data Warehouse Empty)", 
                "is_sideways": True
            }, symbol)

        current_row = df.iloc[-1]
        
        # 1. تحديد الوقت الحالي من فهرس الداتا فريم (يجب أن يكون DatetimeIndex)
        current_time = df.index[-1]
        if not isinstance(current_time, pd.Timestamp):
             # في حال لم يكن الفهرس وقتياً، نحاول جلبه من عمود 'timestamp' إن وجد
             if 'timestamp' in df.columns:
                 current_time = pd.to_datetime(df['timestamp'].iloc[-1])
             else:
                 return await self._format_verdict({"action": "WAIT", "reason": "Timestamp missing in DataFrame df", "is_sideways": True}, symbol)
        
        # القاعدة الأولى: فلتر اللحظات الخطرة (Killzone Filter)
        if not self._get_time_factor(current_time):
            # إذا كنا نملك صفقة، وخرجنا من وقت الجلسة، هل نغلق؟ (يمكن تفعيلها لاحقاً، حالياً HOLD)
            return await self._format_verdict({
                "action": "HOLD", 
                "reason": f"خارج جلسات التداول الآمنة. الوقت: {current_time.strftime('%H:%M')}"
            }, symbol)

        # استخراج سعر الشمعة وسعر الافتتاح لمنتصف الليل.
        current_price = float(current_row['close'])
        
        # استخراج سعر منتصف الليل:
        # نبحث عن أول شمعة في نفس اليوم.
        current_day_str = current_time.strftime('%Y-%m-%d')
        today_data = df.loc[current_day_str]
        
        if today_data.empty:
              return await self._format_verdict({
                  "action": "HOLD", 
                  "reason": "بيانات اليوم الحالي غير مكتملة لتحديد Midnight Open"
              }, symbol)
            
        midnight_open_price = float(today_data.iloc[0]['open'])

        # القاعدة الثانية: انحراف السعر عن Midnight Open
        # ==========================================
        # 🧠 SOVEREIGN LOGIC UPGRADE (V2)
        # ==========================================
        # 1. Downtrend Protection: Use RSI to prevent bad entries.
        # 2. Sideways Protection: Tighten Stop-Loss (simulated via confidence/exit).
        
        # Calculate RSI (Simple 14-period approach for the proxy)
        import numpy as np
        
        if len(df) > 14:
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            
            # Avoid division by zero
            rs = np.where(loss == 0, 100, gain / loss)
            rsi = 100 - (100 / (1 + rs))
            current_rsi = rsi.iloc[-1]
        else:
            current_rsi = 50.0  # Neutral default

        # Basic Trend Detection (SMA 50)
        if len(df) > 50:
            sma_50 = df['close'].rolling(window=50).mean().iloc[-1]
        else:
            sma_50 = current_price
            
        is_downtrend = current_price < sma_50
        is_uptrend = current_price > sma_50
        
        # Determine sideways (Price bouncing closely around SMA)
        is_sideways = abs(current_price - sma_50) / sma_50 < 0.005 # 0.5% deviation
        
        # ==========================================
        # ⚖️ DECISION LOGIC
        # ==========================================
        action = "HOLD"
        reason = ""
        confidence = 0.0
        
        # منطق ICT: السعر تحت افتتاح منتصف الليل = Discount (فرصة شراء)
        if distance_from_midnight < 0.0:
            if current_side == "NONE":
                 # 🛡️ DOWNTREND FILTER: Only buy if RSI is oversold (< 30) or showing momentum (> 40) 
                 # to avoid catching falling knives.
                 if is_downtrend and current_rsi > 30 and current_rsi < 40:
                     action = "HOLD"
                     reason = f"🕒 ICT BUY BLOCKED: سوق هابط (Downtrend) و RSI ({current_rsi:.1f}) غير آمن للدخول."
                 else:
                     action = "BUY"
                     reason = f"🕒 ICT BUY: السعر أقل من الافتتاح [Discount] داخل الجلسة. RSI: {current_rsi:.1f}"
                     confidence = 0.85
                     
            elif current_side == "SHORT":
                 action = "EXIT"
                 reason = f"🕒 ICT EXIT SHORT: السعر وصل لمنطقة الخصم (Discount)."
                 confidence = 1.0
                 
        # منطق ICT: السعر فوق افتتاح منتصف الليل = Premium (فرصة بيع)
        elif distance_from_midnight > 0.0:
            if current_side == "NONE":
                 action = "SELL"
                 reason = f"🕒 ICT SELL/SHORT: السعر أعلى من الافتتاح [Premium] داخل الجلسة."
                 confidence = 0.85
                 
            elif current_side == "LONG":
                 action = "EXIT"
                 reason = f"🕒 ICT EXIT LONG: السعر وصل لمنطقة القسط (Premium)."
                 confidence = 1.0
                 
        # 🛡️ SIDEWAYS FILTER: Tighten Stop-Loss (Force EXIT if conditions slightly turn)
        if is_sideways and current_side != "NONE":
            # If we are in Sidney/Sideways, we want to exit fast on any counter-movement
            if current_side == "LONG" and distance_from_midnight < 0 and current_rsi < 45:
                action = "EXIT"
                reason = "🕒 TIGHT STOP-LOSS: خروج سريع في المسار العرضي لضعف الزخم (RSI < 45)."
                confidence = 0.90
            elif current_side == "SHORT" and distance_from_midnight > 0 and current_rsi > 55:
                action = "EXIT"
                reason = "🕒 TIGHT STOP-LOSS: خروج سريع في المسار العرضي لزيادة الزخم المشبوه (RSI > 55)."
                confidence = 0.90

        if action in ["BUY", "SELL", "EXIT"]:
             return await self._format_verdict({
                 "action": action,
                 "reason": reason,
                 "confidence": confidence,
                 "is_exit": (action == "EXIT"),
                 "is_sideways": is_sideways
             }, symbol)

        return await self._format_verdict({
            "action": "HOLD", 
            "reason": f"استقرار النسق الزمني والتجاه: {current_time.strftime('%H:%M')} | الانحراف: {distance_from_midnight:.2f} | RSI: {current_rsi:.1f}",
            "is_sideways": is_sideways
        }, symbol)

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'is_exit': details.get('is_exit', False),
            'is_sideways': details.get('is_sideways', False)
        }
        self.logger.info(f"verdict ICTTimeJudge: {raw}")
        new_raw = await self.can_i_vote(raw, symbol)
        return new_raw
