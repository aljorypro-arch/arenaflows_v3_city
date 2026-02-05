import sys
import os
from typing import Any, Dict, Optional

# إضافة المسار لضمان الاستيراد الصحيح
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.strategies.active.Judge_Sovereign_V3 import Judge_Sovereign_V3, SwingWaves_V3

# ==============================================================================
# 🗣️ القاضي المتحدث (Sovereign Extended)
# هذا مثال عملي لكيفية "ملء الفراغات" دون لمس الملف الأصلي
# ==============================================================================

class Judge_Sovereign_Extended(Judge_Sovereign_V3):
    """
    نسخة معدلة من القاضي تتحدث (Chatter) حتى في المناطق الصامتة.
    """
    
    async def get_verdict(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        # 1. اطلب الرأي الرسمي من القاضي الأصلي (Monolith)
        # هذا يضمن أن الأساسيات (الموجات، القنص) محسوبة صح
        verdict = await super().get_verdict(symbol)
        
        # 2. هل القاضي صامت؟ (WAIT)
        # المناطق التي أشرت إليها في الصورة هي عادة مناطق "WAIT" أو "DEVELOPING"
        if verdict['direction'] == 'WAIT':
            
            # لنستخرج حالة الموجة الحالية
            debug_info = verdict.get('debug_waves', {})
            structure = debug_info.get('structure', 'UNKNOWN')
            sub_waves = debug_info.get('sub_waves', 0)
            
            # --- تعديلك يبدأ هنا ---
            
            # مثال 1: إذا كان السوق يتطور، قل لي ماذا يفعل بالضبط
            if structure == "DEVELOPING":
                # دعنا نضيف منطقاً بسيطاً لقراءة الشموع الداخلية
                df = self.get_df()
                last_close = df['close'].iloc[-1]
                last_open = df['open'].iloc[-1]
                candle_color = "🟢" if last_close > last_open else "🔴"
                
                # تغيير التعليق ليظهر على الشارت
                verdict['comment'] = f"{candle_color} BATTLE: Fighting inside Wave... (Waves: {sub_waves})"
                
                # يمكنك حتى إجبار النظام على رسم شيء ما
                # verdict['debug_waves']['flat_type'] = "FIGHT_ZONE" 
            
            # مثال 2: إذا كان ينتظر الموجة C
            elif "WAITING_FOR_C" in verdict['comment']:
                b_pct = debug_info.get('b_retracement_pct', 0)
                verdict['comment'] = f"⏳ WAITING C: Current B depth is {b_pct}%"

        # -----------------------------------------------------------
        # 💎 DISCOVERY ENGINE: تحليل تسلسل العزم (The Momentum Sequencer)
        # كما طلبت: تحليل آخر 5-9 قيم من SwingMACD
        # -----------------------------------------------------------
        
        # 1. نحتاج للبيانات الخام لاستخراج الموجات (لأن القاضي لا يرجع التاريخ كامل)
        # لذا سنضطر لاستخدام "القارئ" الداخلي الخاص بنا
        df = self.get_df()
        
        # ملاحظة: نستخدم SwingWaves_V3 الموجودة في الملف الأصلي
        wave_reader = SwingWaves_V3()
        results = wave_reader.analyze_structure(df)
        
        if results:
            # استخراج آخر 9 موجات (Swings)
            swings = [r for r in results if r.get('swing_type') is not None]
            last_swings = swings[-10:] # نأخذ 10 لنضمن وجود 9 فترات مقارنة
            
            if len(last_swings) >= 3:
                
                # -------------------------------------------------------
                # 1. متسلسلة السعر (Price Ratio Sequence) - كما طلبت
                # -------------------------------------------------------
                price_ratios = []
                # نحتاج لحساب طول كل موجة أولاً
                swing_lengths = []
                for i in range(1, len(last_swings)):
                    prev_p = last_swings[i-1]['price_at_swing']
                    curr_p = last_swings[i]['price_at_swing']
                    length = abs(curr_p - prev_p)
                    swing_lengths.append(length)
                
                # ثم نحسب النسبة المئوية للموجة الحالية مقارنة بالتي قبلها
                for i in range(1, len(swing_lengths)):
                    current_len = swing_lengths[i]
                    prev_len = swing_lengths[i-1]
                    if prev_len > 0:
                        ratio = int((current_len / prev_len) * 100)
                        price_ratios.append(f"{ratio}%")
                    else:
                        price_ratios.append("0%")
                        
                seq_str = " | ".join(price_ratios[-5:]) # اعرض آخر 5 فقط للنظافة
                tag_price = f"🌊 P_Ratios: [{seq_str}]"


                # -------------------------------------------------------
                # 2. متسلسلة الزخم (Momentum Force Sequence) - للطاقة
                # -------------------------------------------------------
                # نقارن ارتفاع الهستوجرام (الطاقة)
                forces = [round(abs(s['hist_at_swing']) * 10000, 1) for s in last_swings]
                # forces_str = " | ".join(map(str, forces[-5:]))
                
                # كشف الضغط (Squeeze) باستخدام الزخم
                last_force = forces[-1]
                prev_force = forces[-2]
                
                tag_squeeze = ""
                # الشرط: انخفاض حاد في العزم (أقل من 30% وشمعة صغيرة)
                if prev_force > 15 and last_force < (prev_force * 0.3):
                     tag_squeeze = " 🔥 SQUEEZE"
                
                # -------------------------------------------------------
                # الطباعة النهائية
                # -------------------------------------------------------
                full_msg = f"{tag_price}{tag_squeeze}"
                
                # إضافة للملاحظات
                verdict['comment'] += f" | {full_msg}"

        # 3. أرجع القرار المعدل
        return verdict

# -----------------------------------------------------------
# ملاحظة: لتشغيل هذا الملف، تحتاج لإنشاء Battle Runner جديد
# يستخدم "Judge_Sovereign_Extended" بدلاً من "Judge_Sovereign_V3"
# -----------------------------------------------------------
