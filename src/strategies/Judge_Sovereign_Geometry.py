from typing import Any, Dict, Optional
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
import pandas as pd

class Judge_Sovereign_Geometry(BaseAgent):
    """
    📐 Judge Sovereign Geometry
    ---------------------------
    Specialized in Liquidity Sweeps and Pattern Integrity.
    The 'Architect' of the Sweep Council.
    """

    async def setup(self) -> None:
        self.engine = SwingMACD_v10()
        self.required_timeframes = ['5m']
        self.logger.info(f'[Geometry] 📐 Geometry Compass Calibrated')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            df = self.get_df()
            if df is None or len(df) < 100:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': '🔍 Geometry: Scanning...'}, symbol)

            results = self.engine.calculate(df)
            swings = [r for r in results if r.get('swing_type') is not None]

            if len(swings) < 3:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': '📐 Geometry: Building Pins...'}, symbol)

            p3 = swings[-1]
            s_type = p3['swing_type']
            current_price = results[-1]['close']

            # FLEXIBLE SEARCH for P1 (Same Type)
            p1 = None
            for i in range(len(swings) - 2, -1, -1):
                if swings[i]['swing_type'] == s_type:
                    p1 = swings[i]
                    break

            if not p1:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': f'📐 Geometry: Searching for anchor {s_type}'}, symbol)

            verdict = {'direction': 'WAIT', 'confidence': 0.0, 'comment': '📐 Structure Neutral', 'source': 'GEOMETRY'}

            # --- Bearish Sweep ---
            if s_type == "High Swing":
                is_sweep = p3['price_at_swing'] > p1['price_at_swing']
                is_divergent = p3['hist_at_swing'] < p1['hist_at_swing']
                is_rejected = current_price < p3['price_at_swing']

                if is_sweep and is_divergent:
                    verdict.update({
                        'direction': 'SHORT',
                        'confidence': 80.0,
                        'comment': '📉 GEOMETRY: Bearish Sweep Detected'
                    })

            # --- Bullish Sweep ---
            elif s_type == "Low Swing":
                is_sweep = p3['price_at_swing'] < p1['price_at_swing']
                is_divergent = p3['hist_at_swing'] > p1['hist_at_swing']
                is_rejected = current_price > p3['price_at_swing']

                if is_sweep and is_divergent:
                    verdict.update({
                        'direction': 'LONG',
                        'confidence': 80.0,
                        'comment': '📈 GEOMETRY: Bullish Sweep Detected'
                    })

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Geometry Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Geometry Error: {e}'}, symbol)
