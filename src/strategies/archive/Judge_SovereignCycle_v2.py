
import asyncio
from typing import Any, Dict, Optional, List
from src.core.agent import BaseAgent
from src.libraries.waves.swing_waves_v2 import SwingWaves_v2
from src.lab.SwingSovereignCorrection import SwingSovereignCorrection

class Judge_SovereignCycle_v2(BaseAgent):
    """
    ⚔️ Judge SovereignCycle V2 (The V2 Supreme Commander)
    --------------------------------------------------
    Evolution:
    - Uses 'SwingWaves_v2' (Strict Typed Objects).
    - Implements 'Lower Third Trap' logic natively.
    - Fully decoupled from V1 string dependencies.
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        
        # MANUAL DEBUG LOGGING
        self._log_file = "d:/SovereignCanvas/arenaflows_v2_city/judge_v2_debug.log"
        with open(self._log_file, "w", encoding="utf-8") as f:
            f.write(f"Judge V2 Started at {asyncio.get_event_loop().time()}\n")
            
        self.logger.info(f'[Judge_SovereignCycle_v2] جاهز (V2 Architecture).')

    def _log(self, msg):
        try:
            with open(self._log_file, "a", encoding="utf-8") as f:
                f.write(f"{msg}\n")
        except: pass

    async def get_verdict(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        self._log(f"DEBUG: get_verdict called for {symbol}")
        try:
            # 1. Get Data
            df = self.get_df()
            self._log(f"DEBUG: DF Shape: {df.shape if df is not None else 'None'}")
            
            if df is None or len(df) < 100:
                 self._log("BTC: Insufficient Data")
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Check Decision Mode
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size > 0)
            
            # V2 Experts
            wave_reader = SwingWaves_v2()
            sniper = SwingSovereignCorrection() # V1 Sniper is still trusted for patterns
            
            # 3. DECISION MATRIX
            
            if is_in_trade:
                # --- RIDING MODE ---
                # Use V2 Waves to check for Traps/Weakness
                waves = wave_reader.analyze_structure_v2(df)
                if not waves: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                current_wave = waves[-1]
                
                # Default: HOLD
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"Thinking... (Wave Type: {current_wave.type})",
                    'source': 'SOVEREIGN_V2_MGMT'
                }
                
                # 💀 TRAP LOGIC EXECUTION
                if current_wave.is_trap_candidate:
                    verdict['direction'] = "EXIT"
                    verdict['confidence'] = 1.0
                    verdict['comment'] = f"💀 TRAP DETECTED: Weak Bounce ({current_wave.retracement_ratio:.2f}%) < 38.2%"
                
                # 🛡️ SOVEREIGN STRUCTURE GUARD (New Feature)
                # If Price breaks the low of the PREVIOUS impulse -> EXIT
                # Logic: In a Bull Trend, we should never lose the previous higher low.
                if len(waves) >= 2:
                    last_impulse = None
                    # Find last completed impulse
                    for w in reversed(waves[:-1]):
                        if w.type == 'IMPULSE' and w.histogram_peak > 0: # Bullish Impulse
                            last_impulse = w
                            break
                    
                    if last_impulse:
                         current_price = df.iloc[-1]['close']
                         # Safety line is the START of the impulse (Higher Low)
                         safety_line = last_impulse.price_start 
                         
                         self._log(f"⚔️ GUARD CHECK: Price {current_price} vs Safety {safety_line} (Wave Start: {last_impulse.start_time})")

                         if current_price < safety_line:
                             verdict['direction'] = "EXIT"
                             verdict['confidence'] = 1.0
                             verdict['comment'] = f"🛡️ STRUCTURE BROKEN: Price ({current_price}) < Low ({safety_line})"

                # 👁️ VISUALIZATION DATA
                verdict['debug_waves'] = {
                    "sub_waves": len(waves),
                    "wave_type": current_wave.type,
                    "flat_type": "V2_WAVE",
                    "signal": verdict['direction'],
                    "origin_price": current_wave.price_start
                }
                
                self._log(f"DECISION: {verdict['direction']} | {verdict['comment']}")
                return await self.can_i_vote(verdict, symbol)

            else:
                # --- HUNTING MODE ---
                # Using V1 Sniper (Trusted) + V2 Verification
                results = sniper.detect_correction_pattern(df)
                if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                correction_data = results[-1].get('correction_analysis', {})
                signal = correction_data.get('signal', 'WAITING')
                flat_type = correction_data.get('flat_type', 'UNCLEAR')
                
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"👁️ SCANNING V2: {flat_type} | Signal: {signal}",
                    'source': 'SOVEREIGN_V2_ENTRY'
                }
                
                if signal == "PREPARE_IMPULSE":
                    # Double Check with V2 Waves? 
                    # For now, trust the Sniper.
                    trend = results[-1].get('market_state', {}).get('trend', 'UNKNOWN')
                    
                    if trend == "BULLISH":
                        verdict['direction'] = "LONG"
                        verdict['confidence'] = 0.95
                        verdict['comment'] = f"🎯 SNIPER LONG: {flat_type} Complete"
                    elif trend == "BEARISH":
                        verdict['direction'] = "SHORT"
                        verdict['confidence'] = 0.95
                        verdict['comment'] = f"🎯 SNIPER SHORT: {flat_type} Complete"
                
                self._log(f"DECISION: {verdict['direction']} | {verdict['comment']}")
                return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self._log(f"ERROR: {e}")
            self.logger.error(f"V2 Cycle Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
