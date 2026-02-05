from typing import Any, Dict, Optional
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
import pandas as pd

class Judge_Sovereign_Radar(BaseAgent):
    """
    📡 Judge Sovereign Radar
    ------------------------
    Specialized in Market Structure and Swing Detection.
    The 'Eyes' of the Sweep Council.
    """

    async def setup(self) -> None:
        self.engine = SwingMACD_v10()
        self.required_timeframes = ['5m']
        self.logger.info(f'[Radar] 📡 Eyes Wide Open | Structural Radar Active')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            df = self.get_df()
            if df is None or len(df) < 50:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': '🔍 Radar: Scanning...'}, symbol)

            results = self.engine.calculate(df)
            if not results:
                return await self.can_i_vote({'direction': 'WAIT'}, symbol)

            last_bar = results[-1]
            s_type = last_bar.get('swing_type')

            verdict = {
                'direction': 'WAIT',
                'confidence': 50.0,
                'comment': '🔍 Structure Stable',
                'source': 'RADAR'
            }

            if s_type == "High Swing":
                verdict.update({
                    'direction': 'SHORT',
                    'comment': '📉 RADAR: Pivot High Detected'
                })
            elif s_type == "Low Swing":
                verdict.update({
                    'direction': 'LONG',
                    'comment': '📈 RADAR: Pivot Low Detected'
                })

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Radar Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Radar Error: {e}'}, symbol)
