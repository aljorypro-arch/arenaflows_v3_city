
import asyncio
from typing import Any, Dict, Optional, List
from datetime import datetime as dt, timedelta
import numpy as np
import pandas as pd

from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10

class ATTACKJudge_V2(BaseAgent):
    """
    ⚔️ ATTACKJudge V2 (Momentum Cluster Engine) ⚔️
    
    Improvements from V1:
    1. Cluster-Based Detection: Groups bars into energy waves to avoid noise pivots.
    2. Intensity Decay: Detects "Exhaustion" by comparing Peak Intensities of clusters.
    3. Harmonic Trap: Enters when momentum restarts while price holds the trend.
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        self.engine = SwingMACD_v10()
        
        # ⏳ Initialize Chronos Gate
        from src.agents.chronos_v3 import ChronosGate_V3
        self.chronos = ChronosGate_V3()
        
        self.logger.info(f'[ATTACKJudge_V2] READY | 🚀 Cluster Peak Protocol Active')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 50:
                 return await self.can_i_vote({'direction': 'WAIT'}, symbol)

            # 2. Check Context
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size > 0)
            
            # 🕒 CHRONOS GATE
            if not is_in_trade:
                last_ts = df['timestamp'].iloc[-1]
                sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
                if self.chronos.check_access(sim_time)['status'] == "CLOSED":
                    return await self.can_i_vote({'direction': 'WAIT'}, symbol)

            # 3. Analyze MACD
            results = self.engine.calculate(df)
            if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
            
            last = results[-1]
            prev = results[-2]
            trend = last.get("market_state", {}).get("trend", "UNKNOWN")
            
            # --- V2 CORE: CLUSTER PIXEL LOGIC ---
            hist_series = [r['histogram'] for r in results[-30:]]
            
            def find_micro_divergence_v2(h_list, mode='BULLISH'):
                """
                V2 Logic: Detects exhaustion between histogram CLUSTERS.
                A cluster is a sequence of bars on the same side of the zero line.
                """
                if not h_list: return False
                
                clusters = []
                current_cluster = []
                
                # Group into clusters (Red/Green groups)
                for h in h_list:
                    if not current_cluster:
                        current_cluster.append(h)
                    else:
                        # Check if sign changed
                        if (h >= 0 and current_cluster[0] >= 0) or (h < 0 and current_cluster[0] < 0):
                            current_cluster.append(h)
                        else:
                            clusters.append(current_cluster)
                            current_cluster = [h]
                if current_cluster: clusters.append(current_cluster)
                
                # Filter clusters by the requested mode
                # BULLISH -> We interest in clusters < 0 (Red)
                # BEARISH -> We interest in clusters > 0 (Green)
                target_peaks = []
                for c in clusters:
                    if mode == 'BULLISH' and c[0] < 0:
                        target_peaks.append(min(c)) # Deeper red is 'lower'
                    elif mode == 'BEARISH' and c[0] > 0:
                        target_peaks.append(max(c)) # Higher green is 'higher'
                
                if len(target_peaks) >= 2:
                    p1, p2 = target_peaks[-2], target_peaks[-1]
                    if mode == 'BULLISH' and p2 > p1: # Higher low in red (Failed Expansion)
                        return True
                    if mode == 'BEARISH' and p2 < p1: # Lower high in green (Failed Expansion)
                        return True
                return False

            micro_w = find_micro_divergence_v2(hist_series, 'BULLISH')
            micro_m = find_micro_divergence_v2(hist_series, 'BEARISH')
            
            # Zero-Reverse: Detect acceleration out of the micro-divergence
            acceleration = abs(last['histogram']) > abs(prev['histogram'])
            
            verdict = {
                'direction': 'WAIT',
                'confidence': 0.0,
                'comment': f"V2 SCAN | Trend: {trend} | W:{micro_w} M:{micro_m}",
                'source': 'ATTACK_V2'
            }

            # 4. Management logic
            if is_in_trade:
                if (my_pos.side in ['LONG', 'BUY'] and trend == 'BEARISH') or \
                   (my_pos.side in ['SHORT', 'SELL'] and trend == 'BULLISH'):
                    verdict.update({'direction': 'EXIT', 'confidence': 1.0, 'comment': "⚠️ V2 EXIT: Trend Flip"})
                return await self.can_i_vote(verdict, symbol)

            # 5. Attack V2 Logic (Trend + Cluster Divergence + Acceleration)
            if trend == "BULLISH" and micro_w and acceleration:
                verdict.update({'direction': 'LONG', 'confidence': 99.0, 'comment': "💎 V2 ATTACK: Cluster-W + Accel"})
            
            elif trend == "BEARISH" and micro_m and acceleration:
                verdict.update({'direction': 'SHORT', 'confidence': 99.0, 'comment': "🔥 V2 ATTACK: Cluster-M + Accel"})

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"ATTACK V2 Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Error: {e}'}, symbol)
