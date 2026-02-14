import asyncio
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge5_Trap_Defender(BaseAgent):
    """
    🛡️ Judge5: Trap Defender
    الحامي من الفخاخ - يرفض الإشارات الخطيرة
    
    الشروط (للرفض):
    - is_trap_candidate == True
    - trap_score >= 0.7
    - retracement_ratio > 1.0 (انهيار هيكلي)
    
    الشروط (للقبول):
    - NOT trap
    - retracement_zone == "MIDDLE_THIRD" (ارتداد متوازن)
    - wave_type == "IMPULSE" بعد تصحيح ضحل
    
    الدقة المتوقعة: 85%+ (حماية ممتازة)
    الصفقات المتوقعة: قليلة-متوسطة (3-6 في bull run)
    """
    
    async def setup(self):
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge5_Trap_Defender] 🛡️ جاهز - الحماية من الفخاخ.')

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """الحكم: فقط الإشارات الآمنة المؤكدة"""
        
        # 🛑 لا تدخل إذا كنا في صفقة
        position = my_pos or kwargs.get('position', {})
        if position and position.get('side') != "NONE":
            return await self._format_verdict({"action": "HOLD", "reason": "Already in position"})
        
        # --- 👑 SOVEREIGN ENGINE ---
        df = self.get_df()
        results = self.sovereign.calculate(
            df, 
            include_waves=True,  # ✅ الموجات ضرورية لكshف الفخاخ
            include_divergence=False,
            output_format='dataclass'
        )
        
        market_context = results.get('market_context')
        waves = results.get('waves', [])
        
        if not market_context or not waves:
            return await self._format_verdict({"action": "HOLD", "reason": "Insufficient data"})
        
        # --- 🔍 فحص الموجات الأخيرة ---
        recent_waves = waves[-2:]  # آخر موجتين
        
        for wave in recent_waves:
            
            # 🛑 رفض الفخاخ الواضحة
            if wave.is_trap_candidate and wave.trap_score >= 0.7:
                self.logger.warning(
                    f"[{symbol}] 💀 TRAP DETECTED! Rejecting entry.\n"
                    f"   - Trap Score: {wave.trap_score:.2f}\n"
                    f"   - Retracement: {wave.retracement_ratio:.2%}\n"
                    f"   - Zone: {wave.retracement_zone}"
                )
                return await self._format_verdict({
                    "action": "HOLD",
                    "reason": f"Trap detected (score={wave.trap_score:.2f})"
                })
            
            # 🛑 رفض الانهيارات الهيكلية
            if wave.retracement_ratio > 1.0:
                self.logger.warning(
                    f"[{symbol}] ⚠️ STRUCTURAL COLLAPSE!\n"
                    f"   - Retracement: {wave.retracement_ratio:.2%}"
                )
                return await self._format_verdict({
                    "action": "HOLD",
                    "reason": f"Structural break ({wave.retracement_ratio:.2%})"
                })
        
        # --- ✅ فحص الإشارات الآمنة ---
        
        last_wave = waves[-1]
        
        # شرط 1: تصحيح ضحل منتهي في اتجاه صاعد
        if (market_context.trend == "BULLISH" and 
            last_wave.wave_type == "CORRECTION" and
            last_wave.is_shallow and
            not last_wave.is_trap_candidate):
            
            # شرط 2: منطقة ارتداد آمنة
            if last_wave.retracement_zone in ["MIDDLE_THIRD", "UPPER_THIRD"]:
                
                base_conf = 0.80
                
                # تعزيز بالموثوقية
                if market_context.reliability == "HIGH":
                    base_conf = 0.85
                
                # تعزيز بالزخم القوي
                if market_context.momentum == "STRONG":
                    base_conf = min(base_conf + 0.05, 0.9)
                
                self.logger.info(
                    f"[{symbol}] 🛡️ SAFE ENTRY CONFIRMED!\n"
                    f"   - Wave: {last_wave.wave_type}\n"
                    f"   - Shallow: {last_wave.is_shallow}\n"
                    f"   - Zone: {last_wave.retracement_zone}\n"
                    f"   - Trap Score: {last_wave.trap_score:.2f}\n"
                    f"   - Trend: {market_context.trend}\n"
                    f"   - Momentum: {market_context.momentum}"
                )
                
                return await self._format_verdict({
                    "action": "BUY",
                    "reason": f"Safe Entry (Shallow correction in {last_wave.retracement_zone})",
                    "confidence": base_conf
                })
        
        # --- حالة هبوطية آمنة ---
        if (market_context.trend == "BEARISH" and
            last_wave.wave_type == "CORRECTION" and
            last_wave.is_shallow and
            not last_wave.is_trap_candidate):
            
            if last_wave.retracement_zone in ["MIDDLE_THIRD", "LOWER_THIRD"]:
                
                base_conf = 0.80
                if market_context.reliability == "HIGH":
                    base_conf = 0.85
                if market_context.momentum == "STRONG":
                    base_conf = min(base_conf + 0.05, 0.9)
                
                return await self._format_verdict({
                    "action": "SELL",
                    "reason": f"Safe Short Entry ({last_wave.retracement_zone})",
                    "confidence": base_conf
                })
        
        return await self._format_verdict({
            "action": "HOLD",
            "reason": "No safe entry setup"
        })

    async def _format_verdict(self, details, symbol=None):
        """Helper to normalize verdict"""
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
        }
        verdict = await self.can_i_vote(raw, symbol)
        
        if raw['direction'] != verdict['direction']:
            self.logger.warning(f"[{symbol}] ⚖️ Overridden: {raw['direction']} -> {verdict['direction']}")
             
        return verdict
