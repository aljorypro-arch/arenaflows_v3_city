
import asyncio
from src.core.agent import BaseAgent
# Debugger Hook
from src.tools.debugger.debugger_core import get_debugger
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

class Strategy_Judge_bandar(BaseAgent):
    """
    Judge Bandar: The Aggressive Strategy (+19.55% Logic)
    
    👑 Sovereign Philosophy:
    "In a strong Bull Run, every dip is a buy. Hesitation is the enemy of profit."
    
    🔥 Key Characteristics:
    - Removes `is_shallow` condition (buys ANY correction).
    - Removes crash protection (>120% retracement check).
    - Ignores `current_trend` variable, relies on immediate structural context from previous wave.
    - Designed for MAXIMUM AGGRESSION in parabolic markets.
    
    ⚠️ WARNING:
    - Extremely risky in Bear Markets or Choppy conditions.
    - No "Falling Knife" protection.
    """
    async def setup(self):
        self.vars = {}
        self.debugger = get_debugger()
        self.sovereign = SwingMACD_Sovereign()
        self.required_timeframes = ['15m']
        self.logger.info(f'[Judge_bandar] ⚔️ Judge BRANDAR Activated (Aggressive Mode)')

    def scan_logic(self, idx, close_p, high_p, low_p, ma_val, upper_b, lower_b, win_size, sqz_on):
        """Standard Scan Logic from ArenaScript (Kept for compatibility)"""
        if "os_in_event" not in self.vars:
            self.vars["os_in_event"] = False
            self.vars["os_cnt_cons"] = 0
            self.vars["os_timer"] = 0
            self.vars["os_testing_supp"] = False
            self.vars["os_trigger_idx"] = 0
            self.vars["os_violation"] = False
            self.vars["os_extended"] = False
            self.vars["os_first_viol_idx"] = 0
            
        self.vars["touched"] = (low_p <= upper_b) and (high_p >= lower_b)
        self.vars["should_start"] = self.vars["touched"] and (not self.vars["os_in_event"]) and (not sqz_on)
        self.vars["event_res"] = "NONE"
        if self.vars["should_start"]:
            self.vars["os_in_event"] = True
            self.vars["os_timer"] = 0
            self.vars["os_cnt_cons"] = 0
            self.vars["os_trigger_idx"] = idx
            self.vars["os_violation"] = False
            self.vars["os_extended"] = False
            self.vars["is_supp"] = close_p > ma_val
            self.vars["os_testing_supp"] = self.vars["is_supp"]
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
                if sqz_on:
                    self.vars["os_in_event"] = False
                    return "ABORT"
                if idx > self.vars["os_trigger_idx"]:
                    self.vars["os_timer"] = self.vars["os_timer"] + 1
                self.vars["pass_strict"] = False
                self.vars["pass_relax"] = False
                if self.vars["os_testing_supp"]:
                    self.vars["pass_strict"] = close_p < lower_b
                    self.vars["pass_relax"] = close_p < ma_val
                else:
                    self.vars["pass_strict"] = close_p > upper_b
                    self.vars["pass_relax"] = close_p > ma_val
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
                if self.vars["os_cnt_cons"] >= 2:
                    self.vars["os_in_event"] = False
                    self.vars["event_res"] = "BREAK"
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
        """Judge Bandar Entry Point (Forked from Judge_Occurrence)"""
        position = my_pos or kwargs.get('position', {})
        if position and position.get('side') != "NONE":
             return await self._format_verdict({"action": "HOLD", "reason": "Already in position"})

        # --- Sovereign Engine Calculation ---
        df = self.get_df()
        results = self.sovereign.calculate(df, include_waves=True, output_format='dataclass')
        
        # NOTE: Judge Bandar IGNORES 'market_context' trend! 
        # self.vars["current_trend"] = ... (We don't care!)
        
        waves = results.get('waves', [])
        
        # 🧠 THE BANDAR LOGIC (Aggressive)
        if waves:
            recent_waves = waves[-2:]
            for wave in recent_waves:
                # ⚡ CORE DIFFERENCE: Check for ANY Correction (No is_shallow check)
                if wave.wave_type == 'CORRECTION':    
                    
                    waves_list = results['waves']
                    wave_idx = waves_list.index(wave)
                    
                    if wave_idx > 0:
                        prev_wave = waves_list[wave_idx - 1]
                        
                        self.logger.info(f"[{symbol}] 🌊 Bandar Context:")
                        self.logger.info(f"   - P1: Index={prev_wave.start_index}, Price={prev_wave.price_start:.2f}")
                        self.logger.info(f"   - P2: Index={prev_wave.end_index}, Price={prev_wave.price_peak:.2f}")
                        self.logger.info(f"   - P3: Index={wave.end_index}, Price={wave.price_peak:.2f}")
                        self.logger.info(f"   - الحكم: تصحيح ({wave.retracement_ratio:.2%}) - {wave.retracement_zone}")
                        
                        # 👑 Bandar Logic: Any correction is a setup
                        self.vars["is_bandar_setup"] = True
                        
                        if prev_wave.wave_type == 'IMPULSE':
                            self.vars["bandar_continuation"] = "BULLISH"
                        else:
                            self.vars["bandar_continuation"] = "BEARISH"
                    
                    self.vars["is_bandar_setup"] = True

        # Use Standard Logic Variables to keep debugger happy (Optional but good for stability)
        self.vars["ma_len"] = 20
        self.vars["approx_pct"] = 0.2
        self.vars["win_window"] = 3
        # ... (We skip detailed checkpoints for brevity in this aggressive version, 
        # or we could include them if we wanted to mix logic, but Bandar overrides everything)

        # 👑 BANDAR VERDICT OVERRIDE
        if self.vars.get("is_bandar_setup"):
            structural_intent = self.vars.get("bandar_continuation")
            
            if structural_intent == "BULLISH":
                res = await self._format_verdict({
                    "action": "BUY", 
                    "reason": "Bandar Aggression (Impulse Continuation)", 
                    "confidence": 0.99,
                    "bypass_trend_filter": True
                })
                self.logger.info(f"[{symbol}] 🚀 BANDAR SIGNAL: BUY! (Confidence: 99%)")
                return res
            elif structural_intent == "BEARISH":
                res = await self._format_verdict({
                    "action": "SELL", 
                    "reason": "Bandar Aggression (Impulse Continuation)", 
                    "confidence": 0.99,
                    "bypass_trend_filter": True
                })
                self.logger.info(f"[{symbol}] 📉 BANDAR SIGNAL: SELL! (Confidence: 99%)")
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
        return verdict
