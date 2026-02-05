import asyncio
from typing import Any, Dict, Optional, List
from datetime import datetime as dt, timedelta
import numpy as np
import pandas as pd

from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10

class ATTACKJudge(BaseAgent):
    """
    ⚔️ ATTACKJudge (The Momentum Striker) ⚔️
    
    Strategy Logic:
    1. Higher TF Trend: Respects the dominant trend.
    2. Micro-Attempt: Detects a failed attempt to reverse (Micro-Divergence).
    3. The Trap (Zero-Reverse): Expansion of momentum after the failed reversal attempt.
    4. Attack: Enters aggressively in the direction of the dominant trend.
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        self.engine = SwingMACD_v10()
        
        # ⏳ Initialize Chronos Gate
        from src.agents.chronos_v3 import ChronosGate_V3
        self.chronos = ChronosGate_V3()
        
        self.logger.info(f'[ATTACKJudge] READY | ⚡ Momentum Strike Protocol Active')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 50:
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Check Position
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size > 0)
            
            # 🕒 CHRONOS GATE V3
            if not is_in_trade:
                last_ts = df['timestamp'].iloc[-1]
                sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
                chronos_status = self.chronos.check_access(sim_time)
                if chronos_status['status'] == "CLOSED":
                    return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'CHRONOS LOCKED'}, symbol)

            # 3. Analyze Market Structure
            results = self.engine.calculate(df)
            if not results:
                return await self.can_i_vote({'direction': 'WAIT'}, symbol)
            
            last = results[-1]
            prev = results[-2]
            market_state = last.get("market_state", {})
            trend = market_state.get("trend", "UNKNOWN")
            
            # 4. Micro-Attempt & Trap Detection (Micro-Divergence + Momentum expansion)
            # Find last 2 peaks/valleys in histogram (Micro-Divergence)
            hist = [r['histogram'] for r in results[-15:]]
            
            def find_micro_divergence(h_list, mode='BULLISH'):
                if len(h_list) < 5: return False
                points = []
                for i in range(1, len(h_list)-1):
                    if mode == 'BULLISH': # Searching for higher lows in RED histogram
                        if h_list[i] < 0 and h_list[i] < h_list[i-1] and h_list[i] < h_list[i+1]:
                            points.append(h_list[i])
                    else: # Searching for lower highs in GREEN histogram
                        if h_list[i] > 0 and h_list[i] > h_list[i-1] and h_list[i] > h_list[i+1]:
                            points.append(h_list[i])
                
                if len(points) >= 2:
                    p1, p2 = points[-2], points[-1]
                    if mode == 'BULLISH' and p2 > p1: return True # Failed red expansion (higher low)
                    if mode == 'BEARISH' and p2 < p1: return True # Failed green expansion (lower high)
                return False

            micro_w = find_micro_divergence(hist, 'BULLISH')
            micro_m = find_micro_divergence(hist, 'BEARISH')
            
            # Zero-Reverse: Strong momentum expansion after micro divergence
            zero_reverse = abs(last['histogram']) > abs(prev['histogram']) * 1.5
            
            verdict = {
                'direction': 'WAIT',
                'confidence': 0.0,
                'comment': f"SCANNING | Trend: {trend} | W:{micro_w} M:{micro_m} | Trap: {zero_reverse}",
                'source': 'ATTACK_JUDGE'
            }

            # 5. Attack Logic
            if is_in_trade:
                # Exit logic if trend changes or momentum dies
                if (my_pos.side in ['LONG', 'BUY'] and trend == 'BEARISH') or \
                   (my_pos.side in ['SHORT', 'SELL'] and trend == 'BULLISH'):
                    verdict['direction'] = 'EXIT'
                    verdict['confidence'] = 1.0
                    verdict['comment'] = "⚠️ EXIT: Trend Reversal Detected"
                return await self.can_i_vote(verdict, symbol)

            # --- ENTRY (ATTACK) ---
            if trend == "BULLISH" and micro_w and zero_reverse:
                verdict['direction'] = 'LONG'
                verdict['confidence'] = 98.0
                verdict['comment'] = "🚀 ATTACK LONG: Micro-W + Zero-Reverse Trap in Bull Trend"
            
            elif trend == "BEARISH" and micro_m and zero_reverse:
                verdict['direction'] = 'SHORT'
                verdict['confidence'] = 98.0
                verdict['comment'] = "📉 ATTACK SHORT: Micro-M + Zero-Reverse Trap in Bear Trend"

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"ATTACK Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Error: {e}'}, symbol)
