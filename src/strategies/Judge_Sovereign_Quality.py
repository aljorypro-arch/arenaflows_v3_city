from typing import Any, Dict, Optional
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
from src.agents.chronos_v3 import ChronosGate_V3
import pandas as pd
import numpy as np
from datetime import datetime as dt

class Judge_Sovereign_Quality(BaseAgent):
    """
    💎 Judge Sovereign Quality
    --------------------------
    Specialized in Momentum, Volume, and Time Gates.
    The 'Guardian' of the Sweep Council.
    """

    async def setup(self) -> None:
        self.engine = SwingMACD_v10()
        self.chronos = ChronosGate_V3()
        self.required_timeframes = ['5m']
        self.logger.info(f'[Quality] 💎 Guardian Active | Chronos Gate Synchronized')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            df = self.get_df()
            if df is None or len(df) < 100:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': '🔍 Quality: Initializing...'}, symbol)

            results = self.engine.calculate(df)
            swings = [r for r in results if r.get('swing_type') is not None]
            
            if len(swings) < 3:
                return await self.can_i_vote({'direction': 'WAIT'}, symbol)

            # Context
            last_bar = results[-1]
            current_price = last_bar['close']
            last_ts = df['timestamp'].iloc[-1]
            sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
            
            # CHRONOS GATE
            chronos_status = self.chronos.check_access(sim_time)
            is_open = (chronos_status['status'] == "OPEN")

            p3 = swings[-1]
            s_type = p3['swing_type']
            p3_idx = results.index(p3)

            # Find anchor p1
            p1 = None
            for i in range(len(swings) - 2, -1, -1):
                if swings[i]['swing_type'] == s_type:
                    p1 = swings[i]
                    break
            
            if not p1: return await self.can_i_vote({'direction': 'WAIT'}, symbol)

            verdict = {'direction': 'WAIT', 'confidence': 0.0, 'comment': '💎 Quality Scanning...', 'source': 'QUALITY'}

            # QUALITY LOGIC
            # 1. Divergence Depth (0-40)
            div_strength = (1 - (p3['hist_at_swing'] / p1['hist_at_swing'])) * 40
            # 2. Volume Exhaustion (0-20)
            avg_vol = np.mean([r['volume'] for r in results[-50:]])
            vol_score = 20 if p3['volume'] < avg_vol else (avg_vol / p3['volume']) * 20
            # 3. Velocity (0-40)
            dist = abs(current_price - p3['price_at_swing'])
            time_dist = max(1, len(results) - 1 - p3_idx)
            velocity_score = min(40, (dist / time_dist) * (1000 / current_price * 100))

            q_score = min(100, div_strength + vol_score + velocity_score)

            # Judgment
            if q_score > 60:
                if is_open:
                    verdict.update({
                        'direction': 'LONG' if s_type == "Low Swing" else 'SHORT',
                        'confidence': q_score,
                        'comment': f'🎯 QUALITY: High Grade ({q_score:.1f}%) | 🕒 GATE OPEN'
                    })
                else:
                    verdict.update({
                        'direction': 'WAIT',
                        'comment': f'⚖️ QUALITY: Pattern OK ({q_score:.1f}%) | 🕒 GATE CLOSED'
                    })
            else:
                verdict['comment'] = f'❌ REJECTED: Low Quality ({q_score:.1f}%)'

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Quality Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Quality Error: {e}'}, symbol)
