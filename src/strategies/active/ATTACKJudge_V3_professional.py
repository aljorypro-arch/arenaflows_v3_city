
import asyncio
import logging
from typing import Any, Dict, Optional, List
from datetime import datetime as dt
import numpy as np

# 🏰 IMPORTS (SOVEREIGN PROFESSIONAL - ATTACK DIVISION)
from src.core.agent import BaseAgent
import sys
import os

# Fix for numeric directory name '14'
swingmacd_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../libraries/indicators/swingmacd/14'))
if swingmacd_dir not in sys.path:
    sys.path.append(swingmacd_dir)

from swingmacd_v14_sovereign import SwingMACD_v14_Sovereign, CONFIG

class ATTACKJudge_V3_Professional(BaseAgent):
    """
    ⚔️ ATTACKJudge V3 Professional (Momentum Cluster Engine)
    
    Evolution of V2:
    1.  Uses `SwingMACD_v14_Sovereign` for authoritative MACD data.
    2.  Refines Cluster-Based Detection using Sovereign Histogram.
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
            self.logger.info(f'[ATTACK_V3] CLUSTER ENGINE READY | ⏳ Chronos Active')
        except ImportError:
            self.chronos = None
            self.logger.warning(f'[ATTACK_V3] CLUSTER ENGINE READY | ⚠️ Chronos Missing')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 50:
                 return await self.can_i_vote({'direction': 'WAIT'}, symbol)

            # 2. Check Context
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size != 0)
            
            # 🕒 CHRONOS GATE
            if not is_in_trade and self.chronos:
                last_ts = df['timestamp'].iloc[-1]
                sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
                chronos_status = self.chronos.check_access(sim_time)
                if chronos_status['status'] == "CLOSED":
                    return await self.can_i_vote({'direction': 'WAIT'}, symbol)

            # 3. Analyze MACD (Engine V14)
            results = self.engine.calculate(df)
            if results.empty: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
            
            last = results.iloc[-1]
            prev = results.iloc[-2]
            
            # Determine Trend from MACD line relative to Signal line
            macd_val = last['macd']
            signal_val = last['signal']
            trend = "BULLISH" if macd_val > signal_val else "BEARISH"
            
            # --- V3 CORE: CLUSTER REFII ---
            # We access the last 50 bars of histogram
            hist_series = results['hist'].tail(50).values
            
            def find_micro_divergence_v3(h_list, mode='BULLISH'):
                """
                V3 Logic: Detects exhaustion between histogram CLUSTERS.
                """
                if len(h_list) < 5: return False
                
                clusters = []
                current_cluster = []
                
                for h in h_list:
                    if not current_cluster:
                        current_cluster.append(h)
                    else:
                        # Continue cluster if sign is same
                        if (h >= 0 and current_cluster[0] >= 0) or (h < 0 and current_cluster[0] < 0):
                            current_cluster.append(h)
                        else:
                            clusters.append(current_cluster)
                            current_cluster = [h]
                if current_cluster: clusters.append(current_cluster)
                
                # Filter clusters
                target_peaks = []
                for c in clusters:
                    if mode == 'BULLISH' and c[0] < 0: # Red Clusters
                        target_peaks.append(min(c)) # Maximum negative depth
                    elif mode == 'BEARISH' and c[0] > 0: # Green Clusters
                        target_peaks.append(max(c)) # Maximum positive height
                
                if len(target_peaks) >= 2:
                    p1, p2 = target_peaks[-2], target_peaks[-1]
                    # Divergence: Price usually makes lower low, but Histogram makes higher low
                    # Here we only check histogram contraction (Higher Low in Red, Lower High in Green)
                    if mode == 'BULLISH' and p2 > p1: 
                        return True
                    if mode == 'BEARISH' and p2 < p1: 
                        return True
                return False

            micro_w = find_micro_divergence_v3(hist_series, 'BULLISH')
            micro_m = find_micro_divergence_v3(hist_series, 'BEARISH')
            
            # Zero-Reverse: Acceleration
            acceleration = abs(last['hist']) > abs(prev['hist'])
            
            verdict = {
                'direction': 'WAIT',
                'confidence': 0.0,
                'comment': f"V3 SCAN | Trend: {trend} | W:{micro_w} M:{micro_m}",
                'source': 'ATTACK_V3_PROFESSIONAL'
            }

            # 4. Management logic
            if is_in_trade:
                if (my_pos.side in ['LONG', 'BUY'] and trend == 'BEARISH') or \
                   (my_pos.side in ['SHORT', 'SELL'] and trend == 'BULLISH'):
                    verdict['direction'] = 'EXIT'
                    verdict['confidence'] = 1.0
                    verdict['comment'] = "⚠️ V3 EXIT: MACD Flip"
                return await self.can_i_vote(verdict, symbol)

            # 5. Attack Logic
            if trend == "BULLISH" and micro_w and acceleration:
                verdict['direction'] = 'LONG'
                verdict['confidence'] = 99.0
                verdict['comment'] = "💎 V3 ATTACK: Cluster-W + Accel"
            
            elif trend == "BEARISH" and micro_m and acceleration:
                verdict['direction'] = 'SHORT'
                verdict['confidence'] = 99.0
                verdict['comment'] = "🔥 V3 ATTACK: Cluster-M + Accel"

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"ATTACK V3 Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Error: {e}'}, symbol)
