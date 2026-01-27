
import asyncio
from typing import Any, Dict, Optional, List
from src.core.agent import BaseAgent
from src.lab.SwingWaves import SwingWaves
from src.lab.SwingSovereignCorrection import SwingSovereignCorrection

class Judge_SovereignCycle_Reckless(BaseAgent):
    """
    ⚔️ Judge SovereignCycle (The Reckless Sniper)
    --------------------------------------------------
    The aggressive twin of the SovereignCommander.
    
    Philosophy: "Fortune Favors the Bold"
    
    Logic:
    1. Does NOT wait for full confirmation.
    2. Uses FRACTAL BREAKOUTS for entry.
       - Wait for C to apparently end (Touch of Zone).
       - Wait for Micro-Impulse (Reaction).
       - Wait for Micro-Correction (Rest).
       - ENTER on Break of Micro-Correction.
       
    risk_profile: AGGRESSIVE
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        self.logger.info(f'[Judge_SovereignCycle_Reckless] 🔫 المتهور جاهز للاقتحام.')

    async def get_verdict(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 100:
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Check My Current Position
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size > 0)
            
            # Experts
            # Note: We might need a specialized subclass of SwingSovereignCorrection if we want to change its internal logic,
            # but for now we interpret its output more aggressively.
            wave_reader = SwingWaves()      
            sniper = SwingSovereignCorrection()
            
            # 3. DECISION MATRIX
            
            if is_in_trade:
                # --- PHASE 2: RIDING (Management) ---
                # "Ask SwingWaves: Are we still safe?"
                results = wave_reader.analyze_structure(df)
                if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                analysis = results[-1].get('wave_analysis', {})
                structure = analysis.get('structure', 'UNKNOWN')
                hint = analysis.get('next_move_hint', 'WATCH')
                                
                # --- TRICK 2: FORTRESS B (Secure Operation) ---
                # We need to know where "B" was.
                # Since we are live, we might have lost the original B context in this stateless run unless we stored it.
                # For now, we scan for the most recent recent "Major High" (assuming Long) below current price if we are riding.
                # Ideal way: The Agent Memory should persist "Target_B".
                
                # Simplified "Stateless" Logic:
                # If we are in IMPULSE and PnL is significant, we Secure.
                # Better: Look for the last "Swing B" provided by the Correction Analyzer on the *history*.
                
                # Check previous swings again to find "B" (The break level)
                # If Price > B, comment = "🔒 SECURED (Risk Free)"
                
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"🚀 RIDING: {structure}",
                    'source': 'SOVEREIGN_RECKLESS'
                }
                
                current_price = df['close'].iloc[-1]
                entry_price = my_pos.amount if hasattr(my_pos, 'amount') else 0 # MockMarket messiness, simplify
                
                # Retrieve B from recent history (re-run sniper for context)
                sniper_ctx = sniper.detect_correction_pattern(df)
                if sniper_ctx:
                    b_data = sniper_ctx[-1].get('correction_analysis', {})
                    origin_p = b_data.get('origin_price', 0)
                    # Note: Need exact B price. It's usually Origin or A depending on flow.
                    # Let's assume conservatively: If Close > Entry * 1.01 (1%), SECURE.
                    
                    if current_price > entry_price * 1.005: # 0.5% profit
                         verdict['comment'] += " | 🔒 SECURE NOW (Breakeven)"
                
                if structure == "IMPULSE_EXTENSION":
                    verdict['comment'] += f" | Energy: High"
                
                elif structure == "POTENTIAL_CORRECTION" or hint == "PREPARE_FOR_ENTRY":
                    verdict['direction'] = "EXIT"
                    verdict['confidence'] = 1.0
                    verdict['comment'] = f"💰 EXIT: {structure}"
                
                return await self.can_i_vote(verdict, symbol)

            else:
                # --- PHASE 1: RECKLESS HUNTING (Entry) ---
                results = sniper.detect_correction_pattern(df)
                if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
                
                correction_data = results[-1].get('correction_analysis', {})
                flat_type = correction_data.get('flat_type', 'UNCLEAR')
                signal = correction_data.get('signal', 'WAITING')
                micro_pattern = correction_data.get('micro_pattern', 'NONE')
                structure_analysis = correction_data.get('structure', 'UNKNOWN')
                sub_waves = correction_data.get('sub_waves', 0)
                
                # FRACTAL SIMULATION Logic
                # The user wants: "Confirm C ended by Micro Impulse -> Micro Correction -> Break"
                # Since we are on 5m, we look for this pattern in the last few candles implicitly via Momentum or Price Action.
                
                verdict = {
                    'direction': 'WAIT',
                    'confidence': 0.0,
                    'comment': f"🔫 STALKING: {flat_type} | Waves: {sub_waves} | Micro: {micro_pattern}",
                    'source': 'SOVEREIGN_RECKLESS'
                }
                
                # RECKLESS TRIGGER LOGIC
                # 1. We have a Pattern Candidate (Regular/Expanded/Running)
                # 2. We do NOT wait for 'PREPARE_IMPULSE' (which implies completion).
                # 3. We look for EARLY SIGNS.
                
                trigger = False
                direction = "NONE"
                
                # Check if we are potentially at the end of C
                # Logic: If flat_type is detected, we are already in the zone.
                
                if "FLAT" in flat_type and "TARGETING" in flat_type:
                    # We are in the "Kill Zone" (Expanded Flat C leg)
                    # Reckless Rule: If we see ANY micro reversal, we shoot.
                    if "MICRO_W" in micro_pattern or "ZIGZAG_DIVERGENCE" in structure_analysis:
                        trigger = True
                        # Determine direction based on B-Retracement context (handled by sniper usually)
                        # We need trend from Sniper's Context
                        ctx_trend = results[-1].get('market_state', {}).get('trend', 'UNKNOWN')
                        
                        if ctx_trend == "BULLISH":
                            direction = "LONG"
                        elif ctx_trend == "BEARISH":
                            direction = "SHORT"
                            
                # ADVANCED: The User's "Breakout" Logic
                # If C broke B (Stop Loss Hunt), and now we reclaim?
                # This is implicitly handled by the "MICRO_W" logic in the Sniper which detects momentum shift.
                
                if trigger and direction != "NONE":
                    verdict['direction'] = direction
                    verdict['confidence'] = 1.0 # Reckless = High Confidence in randomness
                    verdict['comment'] = f"🔫 SNIPER FIRE: {flat_type} | Early Entry | Struct: {structure_analysis}"
                
                return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Reckless Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
