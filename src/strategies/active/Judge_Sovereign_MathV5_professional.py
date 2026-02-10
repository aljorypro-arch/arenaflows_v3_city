
import asyncio
import uuid
import logging
from typing import Any, Dict, Optional, List
from datetime import datetime as dt
import numpy as np

# 🏰 IMPORTS (SOVEREIGN PROFESSIONAL - MATH DIVISION)
from src.core.agent import BaseAgent
import sys
import os

# Fix for numeric directory name '14'
swingmacd_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../libraries/indicators/swingmacd/14'))
if swingmacd_dir not in sys.path:
    sys.path.append(swingmacd_dir)

from swingmacd_v14_sovereign import SwingMACD_v14_Sovereign, CONFIG

class Judge_Sovereign_MathV5_Professional(BaseAgent):
    """
    ⚔️ Judge Sovereign Math V5 Professional (The Range Sniper)
    
    Evolution of MathV4:
    1.  Uses `SwingMACD_v14_Sovereign` for precise swing detection.
    2.  Eliminates legacy manual loop for finding last swings.
    3.  Implements strict "Sovereign Decree" compliance.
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
            self.logger.info(f'[MathV5] SNIPER READY | ⏳ Chronos Active')
        except ImportError:
            self.chronos = None
            self.logger.warning(f'[MathV5] SNIPER READY | ⚠️ Chronos Missing')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 50:
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Get Market State from Engine
            results = self.engine.calculate(df)
            if results.empty:
                return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Engine Calculation Failed'}, symbol)
            
            last_item = results.iloc[-1]
            current_price = last_item['close']
            
            # Use improved v14 color logic?
            # v14 calculates MACD/Sig/Hist but color isn't explicitly in 'last_item' unless added.
            # We can derive it or add it to v14 if needed. Or just check Hist slope.
            # Let's derive it here for safety, same logic as v10 but cleaner.
            hist = last_item['hist']
            prev_hist = results.iloc[-2]['hist']
            
            is_green = (hist >= 0) and (hist >= prev_hist)
            is_red = (hist < 0) and (hist <= prev_hist)
            
            # 3. Find Last Swings using v14 columns
            # v14 adds 'swing_high' (bool/1.0) and 'swing_low' (bool/1.0) columns?
            # Actually, v14 logic returns a dataframe with 'swing_high' = 1.0 or NaN?
            # Let's check the code... 
            # In `_detect_swings`: df['swing_high'] = (is_high_swing).astype(float)
            # So we can search backwards for 1.0
            
            last_high_idx = results[results['swing_high'] == 1.0].last_valid_index()
            last_low_idx = results[results['swing_low'] == 1.0].last_valid_index()
            
            last_high_swing = results.loc[last_high_idx, 'high'] if last_high_idx is not None else None
            last_low_swing = results.loc[last_low_idx, 'low'] if last_low_idx is not None else None
            
            if not last_high_swing or not last_low_swing:
                return await self.can_i_vote({
                    'direction': 'WAIT', 
                    'confidence': 30, 
                    'comment': f"Searching for Swings..."
                }, symbol)

            # 4. Chronos Check
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size != 0)
            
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

            # 5. VERDICT LOGIC: RANGE BREAKOUT
            verdict = {
                'verdict_id': str(uuid.uuid4()),
                'version': 'v5_professional',
                'signature': self.name,
                'direction': 'WAIT',
                'confidence': 0.0,
                'entry_price': current_price,
                'stop_loss': None,
                'take_profit': None,
                'comment': f"⌛ IN RANGE: [{last_low_swing:.2f} - {last_high_swing:.2f}]",
                'meta': {'range_high': last_high_swing, 'range_low': last_low_swing}
            }

            # 🟢 LONG BREAKOUT
            if current_price > last_high_swing:
                if is_green:
                    verdict['direction'] = 'LONG'
                    verdict['confidence'] = 98.0
                    verdict['comment'] = f"🚀 BREAKOUT UP: {current_price:.2f} > High {last_high_swing:.2f}"
                else:
                    verdict['comment'] = f"👁️ Fakeout? Price > High but Momentum Weak."

            # 🔴 SHORT BREAKOUT
            elif current_price < last_low_swing:
                if is_red:
                    verdict['direction'] = 'SHORT'
                    verdict['confidence'] = 98.0
                    verdict['comment'] = f"📉 BREAKOUT DOWN: {current_price:.2f} < Low {last_low_swing:.2f}"
                else:
                    verdict['comment'] = f"👁️ Fakeout? Price < Low but Momentum Weak."

            # 6. Position Management
            if is_in_trade:
                side = "LONG" if my_pos.size > 0 else "SHORT"
                # Reversal Logic
                if side == "LONG" and verdict['direction'] == "SHORT":
                    verdict['direction'] = "EXIT"
                    verdict['comment'] = "🔄 REVERSAL EXIT: Short Breakout"
                elif side == "SHORT" and verdict['direction'] == "LONG":
                    verdict['direction'] = "EXIT"
                    verdict['comment'] = "🔄 REVERSAL EXIT: Long Breakout"

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"MathV5 Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
