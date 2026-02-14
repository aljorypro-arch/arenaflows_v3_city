import asyncio
from src.core.agent import BaseAgent
# Debugger Hook
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge_Occurrence(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge_Occurrence] جاهز للمحاكمة (V3 Judge).')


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

    async def get_verdict(self, symbol=None, my_pos=None, **kwargs):
        """V3 Council Entry Point (Enhanced V10)"""
        # 🛑 PROTECTION: Don't vote if we are already in a position
        # Check both the explicit 'my_pos' (from Council V1 path) and kwargs
        position = my_pos or kwargs.get('position', {})
        if position and position.get('side') != "NONE":
             # self.logger.debug(f"[{symbol}] HOLD: Already in {position.get('side')} position.")
             return await self._format_verdict({"action": "HOLD", "reason": "Already in position"})

        # --- إجراء تحليل الموجات باستخدام المحرك السيادي ---
        df = self.get_df()
        results = self.sovereign.calculate(df, include_waves=True, output_format='dataclass')
        
        self.vars["is_shallow_correction"] = False
        self.vars["current_trend"] = results.get('market_context', {}).trend if results.get('market_context') else "NONE"
        
        waves = results.get('waves', [])
        self.logger.info(f"[{symbol}] 🔍 فحص الموجات: شموع={len(df)}, موجات={len(waves)}, اتجاه={self.vars['current_trend']}")
        
        if waves:
            # نركز فقط على آخر موجتين للتأكد من الحالة الحالية
            recent_waves = waves[-2:]
            for wave in recent_waves:
                # التحقق من وجود تصحيح في الثلث العلوي (مؤشر قوي على استمرار الاتجاه)
                # if wave.wave_type == 'CORRECTION' and hasattr(wave, 'is_shallow') and wave.is_shallow:
                if wave.wave_type == 'CORRECTION':    
                    waves_list = results['waves']
                    wave_idx = waves_list.index(wave)
                    if wave_idx > 0:
                        prev_wave = waves_list[wave_idx - 1]
                        self.logger.info(f"[{symbol}] 🌊 سياق النقاط الهيكلية (Shallow Context):")
                        self.logger.info(f"   - P1 (Impulse Start): Index={prev_wave.start_index}, Price={prev_wave.price_start:.2f}")
                        self.logger.info(f"   - P2 (Impulse Peak):  Index={prev_wave.end_index}, Price={prev_wave.price_peak:.2f}")
                        self.logger.info(f"   - P3 (Corr. Peak):   Index={wave.end_index}, Price={wave.price_peak:.2f}")
                        self.logger.info(f"   - P4 (Current/End):  Index={wave.end_index}, Price={wave.price_peak:.2f}")
                        self.logger.info(f"   - الحكم: تصحيح ضحل ({wave.retracement_ratio:.2%}) في المنطقة {wave.retracement_zone}")
                        
                        self.vars["is_shallow_correction"] = True
                        if prev_wave.wave_type == 'IMPULSE':
                            self.vars["shallow_continuation"] = "BULLISH"
                        else:
                            self.vars["shallow_continuation"] = "BEARISH"
                    
                    self.logger.info(f"[{symbol}] [SHALLOW_CORRECTION] 🌊 اكتشاف تصحيح في الثلث العلوي! Ratio: {wave.retracement_ratio:.2%}")
                    self.vars["is_shallow_correction"] = True
        await self.debugger.checkpoint(19, self.vars)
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
        await self.debugger.checkpoint(65, self.vars)
        match self.vars["res"]:
            case "BREAK":
                await self.debugger.checkpoint(70, self.vars)
                if self.vars["os_testing_supp"]:
                    await self.debugger.checkpoint(72, self.vars)
                    return await self._format_verdict({"action": "SELL", "reason": "Support Break", "confidence": 0.9})
                else:
                    await self.debugger.checkpoint(75, self.vars)
                    conf = 0.95 if self.vars.get("is_shallow_correction") else 0.9
                    return await self._format_verdict({"action": "BUY", "reason": "Resistance Break", "confidence": conf})
            case "BOUNCE":
                await self.debugger.checkpoint(79, self.vars)
                if self.vars["os_testing_supp"]:
                    await self.debugger.checkpoint(81, self.vars)
                    conf = 0.85 if self.vars.get("is_shallow_correction") else 0.8
                    return await self._format_verdict({"action": "BUY", "reason": "Support Bounce", "confidence": conf})
                else:
                    await self.debugger.checkpoint(84, self.vars)
                    return await self._format_verdict({"action": "SELL", "reason": "Resistance Bounce", "confidence": 0.8})
            case "FALSE_BREAK":
                await self.debugger.checkpoint(88, self.vars)
                if self.vars["os_testing_supp"]:
                    await self.debugger.checkpoint(90, self.vars)
                    return await self._format_verdict({"action": "BUY", "reason": "Bear Trap", "confidence": 0.7})
                else:
                    await self.debugger.checkpoint(93, self.vars)
                    return await self._format_verdict({"action": "SELL", "reason": "Bull Trap", "confidence": 0.7})
            case _:
                await self.debugger.checkpoint(96, self.vars)
                
                # --- قرار عدواني بناءً على تصحيح الثلث العلوي والاتزان السيادي ---
                if self.vars.get("is_shallow_correction"):
                    # Use the structural impulse direction for high confidence
                    structural_intent = self.vars.get("shallow_continuation")
                    
                    if structural_intent == "BULLISH":
                        res = await self._format_verdict({
                            "action": "BUY", 
                            "reason": "Shallow Correction (Impulse Continuation)", 
                            "confidence": 0.99,
                            "bypass_trend_filter": True
                        })
                        self.logger.info(f"[{symbol}] Verdict: {res.get('direction')} (Structural Bypass)")
                        return res
                    elif structural_intent == "BEARISH":
                        res = await self._format_verdict({
                            "action": "SELL", 
                            "reason": "Shallow Pullback (Impulse Continuation)", 
                            "confidence": 0.99,
                            "bypass_trend_filter": True
                        })
                        self.logger.info(f"[{symbol}] Verdict: {res.get('direction')} (Structural Bypass)")
                        return res
                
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