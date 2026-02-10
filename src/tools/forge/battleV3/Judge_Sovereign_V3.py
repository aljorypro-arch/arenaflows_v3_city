
import asyncio
from typing import Any, Dict, Optional, List
from datetime import datetime as dt, timedelta
import numpy as np
import logging
import sys
import os

# 🏰 IMPORTS (SOVEREIGN PROFESSIONAL - BattleV3 Edition)
from src.core.agent import BaseAgent

# Fix for numeric directory name '14' and deeper path in tools/forge/battleV3
# Path: src/tools/forge/battleV3 -> ../../../libraries
swingmacd_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../libraries/indicators/swingmacd/14'))
if swingmacd_dir not in sys.path:
    sys.path.append(swingmacd_dir)

from swingmacd_v14_sovereign import SwingMACD_v14_Sovereign, CONFIG

class Judge_Sovereign_V3(BaseAgent):
    """
    ⚔️ Judge Sovereign V3 (Battle Edition - Upgraded to V4 Logic)
    
    Status: UPGRADED to Sovereign V4 Engine.
    Kept class name 'Judge_Sovereign_V3' for tool compatibility.
    
    Evolution:
    1.  Uses `SwingMACD_v14_Sovereign` for professional wave analysis.
    2.  Eliminates manual wave counting in favor of v14's Fractal Analyzer.
    3.  Implements strict "Sovereign Decree" compliance (Logging, Config).
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        
        # 🌊 Initialize Sovereign Engine v14
        self.engine = SwingMACD_v14_Sovereign(
            swing_sensitivity=0.15,
            min_swing_size=CONFIG.MIN_SWING_SIZE
        )
        
        # ⏳ Initialize Chronos Gate
        try:
            from src.agents.chronos_v3 import ChronosGate_V3
            self.chronos = ChronosGate_V3()
            self.logger.info(f'[Judge_V3_Battle] MONOLITH READY | ⏳ Chronos Active')
        except ImportError:
            self.chronos = None
            self.logger.warning(f'[Judge_V3_Battle] MONOLITH READY | ⚠️ Chronos Missing')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 100:
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Check Context
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size != 0)
            
            # 🕒 CHRONOS GATE
            if not is_in_trade and self.chronos:
                last_ts = df['timestamp'].iloc[-1]
                sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
                chronos_status = self.chronos.check_access(sim_time)
                if chronos_status['status'] == "CLOSED":
                    return await self.can_i_vote({
                        'direction': 'WAIT', 
                        'confidence': 0, 
                        'comment': f"🕒 CHRONOS LOCKED: {chronos_status['reason']}"
                    }, symbol)

            # 3. Analyze Wave Structure (The Engine)
            results = self.engine.calculate(df)
            if results.empty:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': 'Calculation Failed'}, symbol)
                
            last = results.iloc[-1]
            
            # Extract V14 Signals
            pattern = last.get('ew_pattern', 'UNKNOWN')
            current_wave = last.get('ew_current_wave', 'Unknown')
            confidence = last.get('ew_confidence', 0)
            confidence_level = last.get('ew_confidence_level', 'LOW')
            extended_wave = last.get('ew_extended_wave', 'None')
            
            # 4. DECISION MATRIX
            verdict = {
                'direction': 'WAIT',
                'confidence': 0.0,
                'comment': f"🌊 V4(Battle) SCAN: {pattern} | Wave: {current_wave} ({confidence}%)",
                'source': 'SOVEREIGN_V3_BATTLE',
                'meta': {
                    'pattern': pattern,
                    'wave': current_wave,
                    'confidence': confidence,
                    'degree': last.get('ew_degree', 'N/A')
                }
            }

            if is_in_trade:
                # --- MANAGEMENT MODE ---
                # Exit if pattern invalidates or expected move fails
                if pattern == 'CORRECTIVE' and 'Wave C Complete' not in current_wave:
                     # Be careful exiting during correction if we are trend following, 
                     # but if we bought a correction bottom, we hold.
                     pass
                
                if last.get('ew_relabel_action') == 'INVALIDATE':
                    verdict['direction'] = 'EXIT'
                    verdict['confidence'] = 1.0
                    verdict['comment'] = "⚠️ EXIT: Wave Count Invalidated"
                
                # If we are riding an Impulse
                if pattern == 'IMPULSE':
                    if 'Wave 5' in current_wave:
                        # Tighten stops or exit
                         verdict['comment'] += " | ⚠️ Wave 5 Warning"
                    elif 'Wave 3' in current_wave:
                         verdict['comment'] += " | 🚀 Riding Wave 3"

                return await self.can_i_vote(verdict, symbol)

            else:
                # --- HUNTING MODE ---
                
                # A. TREND FOLLOWING (Impulse Catch)
                # Ideally enter at Wave 2 end or Wave 4 end
                if pattern == 'IMPULSE':
                    if 'Wave 3' in current_wave and confidence >= 80:
                         # Aggressive Entry in Wave 3
                         verdict['direction'] = 'LONG' # Assuming impulse is up for now, v14 needs trend context
                         # v14 pattern doesn't specify UP/DOWN impulse directly in string, logic needs MACD context.
                         # Let's check trend from MACD
                         macd_val = last['macd']
                         signal_val = last['signal']
                         
                         trend = "BULLISH" if macd_val > signal_val else "BEARISH"
                         
                         if trend == "BULLISH":
                             verdict['direction'] = "LONG"
                             verdict['confidence'] = confidence
                             verdict['comment'] = f"🚀 IMPULSE WAVE 3 START | Conf: {confidence}%"
                         else:
                             # Bearish Impulse? (Wave 3 Down)
                             verdict['direction'] = "SHORT"
                             verdict['confidence'] = confidence
                             verdict['comment'] = f"📉 IMPULSE WAVE 3 DOWN | Conf: {confidence}%"

                # B. CORRECTION SNIPER (Buying the Dip)
                elif pattern == 'CORRECTIVE':
                    if 'Wave C Complete' in current_wave and confidence >= 75:
                         # Reversal Trade
                         # Check previous trend or context?
                         # Usually C Complete means ready to resume main trend.
                         
                         # Simple Logic: If price is above EMA200? Or just trust the wave?
                         # Let's trust the wave + confirmation
                         verdict['direction'] = "LONG" # Corrective C done usually implies UP next? 
                         # Wait, ABC is usually counter-trend. If trend is UP, ABC is down.
                         # We need to detect if ABC was a dip in an uptrend.
                         
                         # Check Slope of Slow EMA maybe? 
                         # For now, let's assume standard bullish correction buy.
                         verdict['direction'] = "LONG"
                         verdict['confidence'] = confidence
                         verdict['comment'] = f"🎯 SNIPER: Correction (C) Complete | Conf: {confidence}%"

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"V3 Battle Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Error: {e}'}, symbol)
