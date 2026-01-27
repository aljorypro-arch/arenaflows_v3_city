import asyncio
from typing import Any, Dict, Optional, List
from src.core.agent import BaseAgent
from src.lab.SwingWaves import SwingWaves
from src.lab.SwingSovereignCorrection import SwingSovereignCorrection

class Judge_SovereignCycle(BaseAgent):
    """
    ⚔️ Judge SovereignCycle (The Supreme Commander)
    --------------------------------------------------
    Orchestrates the entire trading lifecycle using specialized experts.
    
    Architectural Logic:
    1. Phase 1 (Hunting): Uses SwingSovereignCorrection to find the "Perfect Entry".
       - Target: End of Correction (Regular Flat, Running Flat).
    
    2. Phase 2 (Riding): Uses SwingWaves to manage the open position.
       - Logic: HOLD while IMPULSE_EXTENSION.
       - Logic: EXIT when POTENTIAL_CORRECTION is detected.
    
    3. Phase 3 (Loop): Returns to Phase 1.
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m'] # Speed of War
        self.logger.info(f'[Judge_SovereignCycle] جاهز لدورة الحياة الكاملة.')

    async def get_verdict(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 100:
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Check My Current Position (The Commander's Status)
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size > 0)
            
            # Experts
            wave_reader = SwingWaves()      # For Managing
            sniper = SwingSovereignCorrection() # For Entry
            
            # 3. DECISION MATRIX
            
            if is_in_trade:
                # --- PHASE 2: RIDING (Management) ---
                # "Ask SwingWaves: Are we still safe?"
                results = wave_reader.analyze_structure(df)
                if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                analysis = results[-1].get('wave_analysis', {})
                structure = analysis.get('structure', 'UNKNOWN')
                hint = analysis.get('next_move_hint', 'WATCH')
                
                current_trend = results[-1].get('market_state', {}).get('trend', 'UNKNOWN')
                
                # Default: HOLD with Thinking
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"Thinking... | Struct: {structure} | Hint: {hint} | Trend: {current_trend}",
                    'source': 'SOVEREIGN_CYCLE_MGMT'
                }
                
                if structure == "IMPULSE_EXTENSION":
                    verdict['comment'] = f"🏇 RIDING: Strong Impulse ({current_trend}) | Energy: High"
                
                elif structure == "POTENTIAL_CORRECTION" or hint == "PREPARE_FOR_ENTRY":
                    # EXIT SIGNAL: The wave is dying
                    verdict['direction'] = "EXIT"
                    verdict['confidence'] = 1.0
                    verdict['comment'] = f"💰 EXIT NOW: Logic ended ({structure})"
                
                return await self.can_i_vote(verdict, symbol)

            else:
                # --- PHASE 1: HUNTING (Entry) ---
                # "Ask SwingSovereignCorrection: Is the correction over?"
                results = sniper.detect_correction_pattern(df)
                if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                ctx = results[-1].get('market_state', {})
                correction_data = results[-1].get('correction_analysis', {})
                
                trend = ctx.get('trend', 'UNKNOWN')
                flat_type = correction_data.get('flat_type', 'UNCLEAR')
                signal = correction_data.get('signal', 'WAITING')
                
                # Thinking Process (Verbose)
                # Show what the sniper is looking at
                b_retracement = correction_data.get('b_retracement_pct', 0)
                origin_p = correction_data.get('origin_price', 0)
                
                structure_analysis = correction_data.get('structure', 'UNKNOWN')
                sub_waves = correction_data.get('sub_waves', 0)
                
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"👁️ SCANNING: {flat_type} | Struct: {structure_analysis} (B={b_retracement}%) | Waves: {sub_waves} | Trend: {trend}",
                    'source': 'SOVEREIGN_CYCLE_ENTRY',
                    'debug_waves': {
                        "flat_type": flat_type,
                        "structure": structure_analysis,
                        "sub_waves": sub_waves,
                        "b_retracement": b_retracement,
                        "origin_price": origin_p,
                        "signal": signal,
                        "trend": trend,
                        "confidence": 0.0,
                        "pattern_type": flat_type
                    }
                }
                
                # ENTRY LOGIC
                if signal == "PREPARE_IMPULSE":
                    # Check for Sovereign Override (Zero Reverse)
                    is_override = (results[-1].get('correction_analysis', {}).get('flat_type', '')).find("ZERO_REVERSE") != -1
                    
                    # We have a confirmed end of correction!
                    if trend == "BULLISH":
                        verdict['direction'] = "LONG"
                        verdict['confidence'] = 0.99 if is_override else 0.95
                        if is_override:
                             verdict['comment'] = f"⚡ SNIPER ZERO REVERSE: Momentum Override"
                        else:
                             verdict['comment'] = f"🎯 SNIPER LONG: {flat_type} Complete"
                             
                    elif trend == "BEARISH":
                        verdict['direction'] = "SHORT"
                        verdict['confidence'] = 0.99 if is_override else 0.95
                        if is_override:
                             verdict['comment'] = f"⚡ SNIPER ZERO REVERSE: Momentum Override"
                        else:
                             verdict['comment'] = f"🎯 SNIPER SHORT: {flat_type} Complete"
                else:
                    # Explain WHY we are waiting
                    if b_retracement > 0:
                        verdict['comment'] += f" | Waiting for C (Signal: {signal})"
                
                return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Cycle Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
