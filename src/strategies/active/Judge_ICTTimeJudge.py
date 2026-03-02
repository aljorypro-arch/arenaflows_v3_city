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

class Strategy_ICTTimeJudge(BaseAgent):
    """
    ⚔️ 🕒 ICT Time Judge (Mathematical Proxy)
    
    قاضي زمني بحت يعمل بقواعد ICT المستخلصة من الذكاء الاصطناعي:
    - يراقب جلسات التداول (New York / London).
    - يدرس انحراف السعر الحالي عن سعر افتتاح منتصف الليل (Midnight Open).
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
        distance_from_midnight = current_price - midnight_open_price
        
        action = "HOLD"
        reason = ""
        confidence = 0.0
        
        # منطق ICT: 
        # السعر تحت افتتاح منتصف الليل = Discount (فرصة شراء)
        # السعر فوق افتتاح منتصف الليل = Premium (فرصة بيع)
        
        if distance_from_midnight < 0.0:
            if current_side == "NONE":
                 action = "BUY"
                 reason = f"🕒 ICT BUY: السعر ({current_price:.2f}) أقل من افتتاح منتصف الليل ({midnight_open_price:.2f}) [Discount] داخل جلسة تداول."
                 confidence = 0.85
            elif current_side == "SHORT":
                 # السعر وصل لمنطقة شراء، قد يكون وقت إغلاق صفقة البيع
                 action = "EXIT"
                 reason = f"🕒 ICT EXIT SHORT: السعر وصل لمنطقة الخصم (Discount)."
                 confidence = 1.0
        elif distance_from_midnight > 0.0:
            if current_side == "NONE":
                 action = "SELL"
                 reason = f"🕒 ICT SELL/SHORT: السعر ({current_price:.2f}) أعلى من افتتاح منتصف الليل ({midnight_open_price:.2f}) [Premium] داخل جلسة تداول."
                 confidence = 0.85
            elif current_side == "LONG":
                 action = "EXIT"
                 reason = f"🕒 ICT EXIT LONG: السعر وصل لمنطقة القسط (Premium)."
                 confidence = 1.0

        if action in ["BUY", "SELL", "EXIT"]:
             return await self._format_verdict({
                 "action": action,
                 "reason": reason,
                 "confidence": confidence,
                 "is_exit": (action == "EXIT")
             }, symbol)

        return await self._format_verdict({
            "action": "HOLD", 
            "reason": f"استقرار النسق الزمني. الوقت: {current_time.strftime('%H:%M')} | الانحراف: {distance_from_midnight:.2f}"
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
