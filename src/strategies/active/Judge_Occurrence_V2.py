import asyncio
from src.core.agent import BaseAgent
# Debugger Hook
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge_Occurrence_V2(BaseAgent):
    """
    👑⚡ Judge Occurrence V2 - Enhanced with Full Sovereign Power
    
    التحسينات:
    - ✅ كشف التباعدات (Divergences)
    - ✅ فلتر الفخاخ المتقدم (trap_score)
    - ✅ استخدام market_context.confidence & reliability
    - ✅ قياس قوة الموجات
    - ✅ استخدام market_intent
    """
    
    async def setup(self):
        self.vars = {}
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge_Occurrence_V2] 👑 جاهز للمحاكمة المحسنة.')


    def scan_logic(self, idx, close_p, high_p, low_p, ma_val, upper_b, lower_b, win_size, sqz_on):
        """Generated from ArenaScript function"""
        #  Validate Inputs
        #  We expect state variables to be in global 'self.vars' for persistence
        #  Initialization
        if "os_in_event" not in self.vars:
            self.vars["os_in_event"] = False
            self.vars["os_cnt_cons"] = 0
            self.vars["os_timer"] = 0
            self.vars["os_testing_supp"] = False
            self.vars["os_trigger_idx"] = 0
            self.vars["os_violation"] = False
            self.vars["os_extended"] = False
            self.vars["os_first_viol_idx"] = 0
        #  --- Trigger Event ---
        self.vars["touched"] = (low_p <= upper_b) and (high_p >= lower_b)
        #  Check crossover manually since 'ta.crossover' needs series usually, but we assume raw values here or handle it outside
        #  Simplified trigger: Touch Zone
        self.vars["should_start"] = self.vars["touched"] and (not self.vars["os_in_event"]) and (not sqz_on)
        self.vars["event_res"] = "NONE"
        if self.vars["should_start"]:
            self.vars["os_in_event"] = True
            self.vars["os_timer"] = 0
            self.vars["os_cnt_cons"] = 0
            self.vars["os_trigger_idx"] = idx
            self.vars["os_violation"] = False
            self.vars["os_extended"] = False
            #  Determine if testing support (coming from above) or resistance (coming from below)
            #  Simple heuristic: compare close to MA
            self.vars["is_supp"] = close_p > ma_val
            self.vars["os_testing_supp"] = self.vars["is_supp"]
            #  Check immediate violation
            self.vars["is_viol"] = False
            if self.vars["is_supp"]:
                self.vars["is_viol"] = close_p < lower_b
            else:
                self.vars["is_viol"] = close_p > upper_b
            if self.vars["is_viol"]:
                self.vars["os_cnt_cons"] = 1
                self.vars["os_violation"] = True
                self.vars["os_first_viol_idx"] = idx
        else:
            if self.vars["os_in_event"]:
                #  Abort on Squeeze
                if sqz_on:
                    self.vars["os_in_event"] = False
                    return "ABORT"
                #  Update Timer
                if idx > self.vars["os_trigger_idx"]:
                    self.vars["os_timer"] = self.vars["os_timer"] + 1
                #  Checks
                self.vars["pass_strict"] = False
                self.vars["pass_relax"] = False
                if self.vars["os_testing_supp"]:
                    self.vars["pass_strict"] = close_p < lower_b
                    self.vars["pass_relax"] = close_p < ma_val
                else:
                    self.vars["pass_strict"] = close_p > upper_b
                    self.vars["pass_relax"] = close_p > ma_val
                #  Violation Logic
                if self.vars["os_cnt_cons"] == 0:
                    if self.vars["pass_strict"]:
                        self.vars["os_cnt_cons"] = 1
                        self.vars["os_violation"] = True
                        self.vars["os_first_viol_idx"] = idx
                else:
                    if self.vars["pass_relax"]:
                        self.vars["os_cnt_cons"] = self.vars["os_cnt_cons"] + 1
                    else:
                        self.vars["os_cnt_cons"] = 0
                #  --- Verdict Generation ---
                #  1. Break (2 consecutive closes outside)
                if self.vars["os_cnt_cons"] >= 2:
                    self.vars["os_in_event"] = False
                    self.vars["event_res"] = "BREAK"
                #  2. Time Limit Reached
                elif self.vars["os_timer"] >= win_size:
                    if (self.vars["os_cnt_cons"] == 1) and (not self.vars["os_extended"]):
                        self.vars["os_extended"] = True
                    else:
                        self.vars["os_in_event"] = False
                        if not self.vars["os_violation"]:
                            self.vars["event_res"] = "BOUNCE"
                        else:
                            self.vars["event_res"] = "FALSE_BREAK"
        return self.vars["event_res"]

    def _calculate_wave_strength(self, wave):
        """
        🔥 قياس قوة الموجة
        
        Returns:
            float: قوة الموجة (0.0 - 5.0+)
        """
        duration = wave.end_index - wave.start_index
        if duration <= 0:
            return 0.0
        
        strength = abs(wave.histogram_sum) / duration
        return strength
    
    def _analyze_divergences(self, divergences, trend):
        """
        🔍 تحليل التباعدات واستخراج الإشارات القوية
        
        Args:
            divergences: قائمة التباعدات من المحرك
            trend: الاتجاه الحالي (BULLISH/BEARISH)
            
        Returns:
            dict: معلومات التباعد أو None
        """
        if not divergences:
            return None
        
        # فلترة التباعدات القوية فقط (confidence > 0.75)
        strong_divs = [d for d in divergences if d.confidence > 0.75]
        
        if not strong_divs:
            return None
        
        # آخر تباعد قوي
        latest = strong_divs[-1]
        
        # تحديد نوع التباعد وتوافقه مع الاتجاه
        div_info = {
            'type': latest.divergence_type,
            'confidence': latest.confidence,
            'description': latest.description,
            'aligns_with_trend': False
        }
        
        # التباعد العادي = إشارة انعكاس
        if 'REGULAR_BULLISH' in latest.divergence_type:
            div_info['signal'] = 'BUY'
            div_info['aligns_with_trend'] = (trend == 'BULLISH')
        elif 'REGULAR_BEARISH' in latest.divergence_type:
            div_info['signal'] = 'SELL'
            div_info['aligns_with_trend'] = (trend == 'BEARISH')
        # التباعد الخفي = إشارة استمرار
        elif 'HIDDEN_BULLISH' in latest.divergence_type:
            div_info['signal'] = 'BUY'
            div_info['aligns_with_trend'] = (trend == 'BULLISH')
            div_info['confidence'] *= 0.9  # ثقة أقل قليلاً
        elif 'HIDDEN_BEARISH' in latest.divergence_type:
            div_info['signal'] = 'SELL'
            div_info['aligns_with_trend'] = (trend == 'BEARISH')
            div_info['confidence'] *= 0.9
        
        return div_info

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """V3 Council Entry Point (Enhanced V2)"""
        # 🛑 PROTECTION: Don't vote if we are already in a position
        position = my_pos or kwargs.get('position', {})
        if position and position.get('side') != "NONE":
             return await self._format_verdict({"action": "HOLD", "reason": "Already in position"})

        # --- 👑 SOVEREIGN ENGINE: Full Power Mode ---
        df = self.get_df()
        results = self.sovereign.calculate(
            df, 
            include_waves=True,
            include_divergence=True,  # ✅ جديد: تفعيل التباعدات
            output_format='dataclass'
        )
        
        # --- استخراج البيانات ---
        market_context = results.get('market_context')
        waves = results.get('waves', [])
        divergences = results.get('divergences', [])  # ✅ جديد
        
        self.vars["is_shallow_correction"] = False
        self.vars["current_trend"] = market_context.trend if market_context else "NONE"
        self.vars["market_confidence"] = market_context.confidence if market_context else 0.5
        self.vars["market_reliability"] = market_context.reliability if market_context else "MEDIUM"
        self.vars["market_intent"] = market_context.market_intent if market_context else "TRANSITION"
        
        self.logger.info(f"[{symbol}] 🔍 تحليل سيادي: شموع={len(df)}, موجات={len(waves)}, تباعدات={len(divergences)}")
        self.logger.info(f"[{symbol}] 📊 السياق: اتجاه={self.vars['current_trend']}, نية={self.vars['market_intent']}, ثقة={self.vars['market_confidence']:.2f}, موثوقية={self.vars['market_reliability']}")
        
        # --- ✅ جديد: تحليل التباعدات ---
        div_signal = self._analyze_divergences(divergences, self.vars["current_trend"])
        if div_signal:
            self.logger.info(f"[{symbol}] 🔍 تباعد مكتشف: {div_signal['type']} (ثقة={div_signal['confidence']:.2f})")
        
        # --- تحليل الموجات ---
        if waves:
            recent_waves = waves[-2:]
            for wave in recent_waves:
                trend = self.vars.get("current_trend", "NONE")
                
                # ✅ جديد: فلتر الفخاخ المتقدم
                if wave.is_trap_candidate and wave.trap_score > 0.7:
                    self.logger.warning(
                        f"[{symbol}] 💀 فخ مكتشف! trap_score={wave.trap_score:.2f}, "
                        f"retracement={wave.retracement_ratio:.2%}, zone={wave.retracement_zone}"
                    )
                    continue  # تجاهل هذه الموجة
                
                # ✅ جديد: قياس قوة الموجة
                wave_strength = self._calculate_wave_strength(wave)
                
                # تحديد صلاحية الموجة
                is_valid_dip = (wave.wave_type == 'CORRECTION' and trend == "BULLISH")
                is_valid_bounce = (wave.wave_type == 'IMPULSE' and trend == "BEARISH")
                
                if (is_valid_dip or is_valid_bounce):
                    # حماية: رفض الانهيارات الكاملة
                    if wave.retracement_ratio > 1.2:
                        self.logger.warning(f"[{symbol}] ⚠️ انهيار هيكلي: {wave.retracement_ratio:.2%}")
                        continue
                    
                    # ✅ جديد: رفض الموجات الضعيفة جداً
                    if wave_strength < 0.3:
                        self.logger.warning(f"[{symbol}] ⚠️ موجة ضعيفة: strength={wave_strength:.2f}")
                        continue

                    waves_list = results['waves']
                    wave_idx = waves_list.index(wave)
                    if wave_idx > 0:
                        prev_wave = waves_list[wave_idx - 1]
                        self.logger.info(f"[{symbol}] 🌊 نقاط هيكلية (Trend: {trend}, Strength: {wave_strength:.2f}):")
                        self.logger.info(f"   - P1 (Origin): Index={prev_wave.start_index}, Price={prev_wave.price_start:.2f}")
                        self.logger.info(f"   - P2 (Peak):   Index={prev_wave.end_index}, Price={prev_wave.price_peak:.2f}")
                        self.logger.info(f"   - P3 (Current): Index={wave.end_index}, Price={wave.price_peak:.2f}")
                        self.logger.info(f"   - التحليل: retracement={wave.retracement_ratio:.2%}, zone={wave.retracement_zone}")
                        
                        self.vars["is_shallow_correction"] = True
                        self.vars["shallow_continuation"] = trend
                        self.vars["wave_strength"] = wave_strength
                        
        await self.debugger.checkpoint(19, self.vars)
        
        # --- باقي المنطق الأصلي (scan_logic) ---
        self.vars["ma_len"] = 20
        await self.debugger.checkpoint(20, self.vars)
        self.vars["approx_pct"] = 0.2
        await self.debugger.checkpoint(21, self.vars)
        self.vars["win_window"] = 3
        await self.debugger.checkpoint(24, self.vars)
        self.vars["ma_val"] = 0.0
        await self.debugger.checkpoint(25, self.vars)
        if "EMA" == "SMA":
            await self.debugger.checkpoint(26, self.vars)
            self.vars["ma_val"] = await self.ta.sma(self.get_df(), "close", self.vars["ma_len"])
        else:
            await self.debugger.checkpoint(28, self.vars)
            self.vars["ma_val"] = await self.ta.ema(self.get_df(), "close", self.vars["ma_len"])
        await self.debugger.checkpoint(31, self.vars)
        self.vars["upper"] = self.vars["ma_val"] * (1 + self.vars["approx_pct"] / 100)
        await self.debugger.checkpoint(32, self.vars)
        self.vars["lower"] = self.vars["ma_val"] * (1 - self.vars["approx_pct"] / 100)
        await self.debugger.checkpoint(36, self.vars)
        self.vars["bb_basis"] = await self.ta.sma(self.get_df(), "close", 20)
        await self.debugger.checkpoint(37, self.vars)
        self.vars["bb_dev"] = 2.0 * await self.ta.stdev(self.get_df(), "close", 20)
        await self.debugger.checkpoint(38, self.vars)
        self.vars["upper_bb"] = self.vars["bb_basis"] + self.vars["bb_dev"]
        await self.debugger.checkpoint(39, self.vars)
        self.vars["lower_bb"] = self.vars["bb_basis"] - self.vars["bb_dev"]
        await self.debugger.checkpoint(42, self.vars)
        self.vars["kc_basis"] = await self.ta.sma(self.get_df(), "close", 20)
        await self.debugger.checkpoint(43, self.vars)
        self.vars["range_kc"] = await self.ta.tr(self.get_df(), True)
        await self.debugger.checkpoint(44, self.vars)
        self.vars["avg_range"] = await self.ta.sma(self.get_df(), self.vars["range_kc"], 20)
        await self.debugger.checkpoint(45, self.vars)
        self.vars["upper_kc"] = self.vars["kc_basis"] + (self.vars["avg_range"] * 1.5)
        await self.debugger.checkpoint(46, self.vars)
        self.vars["lower_kc"] = self.vars["kc_basis"] - (self.vars["avg_range"] * 1.5)
        await self.debugger.checkpoint(48, self.vars)
        self.vars["is_sqz"] = (self.vars["upper_bb"] < self.vars["upper_kc"]) and (self.vars["lower_bb"] > self.vars["lower_kc"])
        await self.debugger.checkpoint(56, self.vars)
        if "idx_counter" not in self.vars:
            await self.debugger.checkpoint(57, self.vars)
            self.vars["idx_counter"] = 0
        await self.debugger.checkpoint(58, self.vars)
        self.vars["idx_counter"] = self.vars["idx_counter"] + 1
        await self.debugger.checkpoint(62, self.vars)
        self.vars["res"] = self.scan_logic(self.vars["idx_counter"], self.get_df()["close"].iloc[-1], self.get_df()["high"].iloc[-1], self.get_df()["low"].iloc[-1], self.vars["ma_val"], self.vars["upper"], self.vars["lower"], self.vars["win_window"], self.vars["is_sqz"])
        
        # --- 👑 Enhanced Decision Logic ---
        await self.debugger.checkpoint(65, self.vars)
        match self.vars["res"]:
            case "BREAK":
                await self.debugger.checkpoint(70, self.vars)
                if self.vars["os_testing_supp"]:
                    await self.debugger.checkpoint(72, self.vars)
                    # ✅ جديد: التحقق من التباعد المعاكس
                    if div_signal and div_signal['signal'] == 'BUY':
                        self.logger.warning(f"[{symbol}] ⚠️ تباعد صعودي أثناء كسر الدعم - تراجع محتمل")
                        return await self._format_verdict({"action": "HOLD", "reason": "Divergence conflicts with Support Break"})
                    return await self._format_verdict({"action": "SELL", "reason": "Support Break", "confidence": 0.9})
                else:
                    await self.debugger.checkpoint(75, self.vars)
                    conf = 0.95 if self.vars.get("is_shallow_correction") else 0.9
                    
                    # ✅ جديد: تعزيز الثقة بالتباعد
                    if div_signal and div_signal['signal'] == 'BUY' and div_signal['aligns_with_trend']:
                        conf = min(conf + 0.03, 0.99)
                        self.logger.info(f"[{symbol}] 🔥 تباعد صعودي يدعم الاختراق!")
                    
                    # ✅ جديد: تعديل الثقة بناءً على market_context
                    if self.vars["market_reliability"] == "HIGH" and self.vars["market_confidence"] >= 0.8:
                        conf = min(conf + 0.02, 0.99)
                    elif self.vars["market_reliability"] == "LOW":
                        conf = max(conf - 0.1, 0.6)
                    
                    return await self._format_verdict({"action": "BUY", "reason": "Resistance Break", "confidence": conf})
                    
            case "BOUNCE":
                await self.debugger.checkpoint(79, self.vars)
                if self.vars["os_testing_supp"]:
                    await self.debugger.checkpoint(81, self.vars)
                    conf = 0.85 if self.vars.get("is_shallow_correction") else 0.8
                    
                    # ✅ جديد: التحقق من تباعد صعودي
                    if div_signal and div_signal['signal'] == 'BUY':
                        conf = min(conf + 0.05, 0.95)
                        self.logger.info(f"[{symbol}] 🔥 تباعد صعودي يدعم ارتداد الدعم!")
                    
                    # ✅ جديد: تعديل بناءً على market_context
                    if self.vars["market_reliability"] == "HIGH":
                        conf = min(conf + 0.02, 0.95)
                    
                    return await self._format_verdict({"action": "BUY", "reason": "Support Bounce", "confidence": conf})
                else:
                    await self.debugger.checkpoint(84, self.vars)
                    conf = 0.8
                    
                    # ✅ جديد: التحقق من تباعد هبوطي
                    if div_signal and div_signal['signal'] == 'SELL':
                        conf = min(conf + 0.05, 0.9)
                    
                    return await self._format_verdict({"action": "SELL", "reason": "Resistance Bounce", "confidence": conf})
                    
            case "FALSE_BREAK":
                await self.debugger.checkpoint(88, self.vars)
                if self.vars["os_testing_supp"]:
                    await self.debugger.checkpoint(90, self.vars)
                    conf = 0.7
                    
                    # ✅ جديد: تعزيز الثقة بالتباعد الصعودي
                    if div_signal and div_signal['signal'] == 'BUY':
                        conf = 0.85
                        self.logger.info(f"[{symbol}] 🔥 تباعد صعودي + فخ هبوطي = فرصة قوية!")
                    
                    return await self._format_verdict({"action": "BUY", "reason": "Bear Trap", "confidence": conf})
                else:
                    await self.debugger.checkpoint(93, self.vars)
                    conf = 0.7
                    
                    if div_signal and div_signal['signal'] == 'SELL':
                        conf = 0.85
                    
                    return await self._format_verdict({"action": "SELL", "reason": "Bull Trap", "confidence": conf})
                    
            case _:
                await self.debugger.checkpoint(96, self.vars)
                
                # --- قرار عدواني بناءً على التصحيح الضحل ---
                if self.vars.get("is_shallow_correction"):
                    structural_intent = self.vars.get("shallow_continuation")
                    wave_strength = self.vars.get("wave_strength", 0)
                    
                    # ✅ جديد: التحقق من market_intent
                    if self.vars["market_intent"] == "TREND_CONTINUATION" and wave_strength >= 0.5:
                        base_conf = 0.99
                        
                        # تعزيز بالتباعد
                        if div_signal and div_signal['aligns_with_trend']:
                            base_conf = 0.99
                            self.logger.info(f"[{symbol}] 🔥🔥 تأكيد ثلاثي: موجة + اتجاه + تباعد!")
                        
                        if structural_intent == "BULLISH":
                            res = await self._format_verdict({
                                "action": "BUY", 
                                "reason": f"Shallow Correction (Impulse Continuation) [Strength={wave_strength:.2f}]", 
                                "confidence": base_conf,
                                "bypass_trend_filter": True
                            })
                            self.logger.info(f"[{symbol}] ✅ Verdict: {res.get('direction')} (Structural + Sovereign)")
                            return res
                        elif structural_intent == "BEARISH":
                            res = await self._format_verdict({
                                "action": "SELL", 
                                "reason": f"Shallow Pullback (Impulse Continuation) [Strength={wave_strength:.2f}]", 
                                "confidence": base_conf,
                                "bypass_trend_filter": True
                            })
                            self.logger.info(f"[{symbol}] ✅ Verdict: {res.get('direction')} (Structural + Sovereign)")
                            return res
                
                # ✅ جديد: فرصة تباعد قوية بدون إشارة scan
                if div_signal and div_signal['confidence'] >= 0.85:
                    self.logger.info(f"[{symbol}] 🔥 تباعد قوي جداً بدون إشارة scan - احتمال انعكاس")
                    return await self._format_verdict({
                        "action": div_signal['signal'],
                        "reason": f"Strong Divergence: {div_signal['type']}",
                        "confidence": 0.75
                    })
                
                return await self._format_verdict({"action": "HOLD", "reason": "Scanning..."})

    async def _format_verdict(self, details, symbol=None):
        """Helper to normalize verdict and apply sovereignty filter"""
        raw = {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('reason', ''),
            'bypass_trend_filter': details.get('bypass_trend_filter', False)
        }
        verdict = await self.can_i_vote(raw, symbol)
        
        if raw['direction'] != verdict['direction']:
             self.logger.warning(f"[{symbol}] ⚖️ Sovereign Filter Overrode Verdict: {raw['direction']} -> {verdict['direction']} | Reason: {verdict.get('comment')}")
             
        return verdict
