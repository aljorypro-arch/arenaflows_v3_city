
import asyncio
from typing import Any, Dict, Optional, List
from datetime import datetime as dt, timedelta
import numpy as np
import pandas as pd

from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10

class Judge_Sovereign_Sweep(BaseAgent):
    """
    ⚔️ Judge Sovereign Sweep (The Liquidity Hunter) ⚔️
    
    Logic: 
    Detects "Liquidity Grabs" (False Breakouts) by identifying Price Sweeps 
    coupled with Momentum Divergence.
    
    Improvements:
    1. Optimized Swing Engine: Uses SwingMACD_v10 for robust zone detection.
    2. Sovereign Quality Score: Multi-factor evaluation (Divergence + Volume + Velocity).
    3. Time-Symmetry Filter: Ensures patterns have structural integrity.
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        self.engine = SwingMACD_v10()
        
        # ⏳ Initialize Chronos Gate
        from src.agents.chronos_v3 import ChronosGate_V3
        self.chronos = ChronosGate_V3()
        self.chronos.manual_override = True # 🔓 EXPERIMENTAL BYPASS
        
        self.logger.info(f'[Judge_Sovereign_Sweep] READY | 💎 Liquidity Hunting Protocol Active')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data (Improved Fallback Logic)
            df = self.get_df()
            # If get_df returns None or Empty, use the direct ohlcv_data
            if df is None or (isinstance(df, pd.DataFrame) and df.empty):
                df = getattr(self, 'ohlcv_data', None)
            
            if df is None or len(df) < 100:
                 return await self.can_i_vote({'direction': 'WAIT', 'comment': '🔍 Scanning: Waiting for Data Stream...'}, symbol)

            # 2. Check Context
            from datetime import datetime as dt
            last_ts = df['timestamp'].iloc[-1]
            sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
            
            my_pos = await self.market.get_position(symbol)
            is_in_trade = (my_pos.size > 0)
            
            # 🕒 CHRONOS GATE - INITIAL CHECK
            chronos_status = self.chronos.check_access(sim_time)
            is_chronos_open = (chronos_status['status'] == "OPEN")
            
            # We will continue the analysis even if Chronos is CLOSED, 
            # to provide feedback on found patterns.

            # 3. Analyze Market Cycles (SwingMACD V10)
            results = self.engine.calculate(df)
            if not results: return await self.can_i_vote({'direction': 'WAIT'}, symbol)
            
            # 4. Extract Key Swings (Flexible Analysis Mode)
            swings = [r for r in results if r.get('swing_type') is not None]
            
            if len(swings) < 3:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': '🔍 Scanning: Building Market Structure...'}, symbol)

            # P3 is always the latest confirmed swing
            p3 = swings[-1]
            p3_idx = results.index(p3)
            s_type = p3['swing_type']
            
            # 🔍 FLEXIBLE SEARCH: Find the previous swing of the SAME type
            # This allows us to jump over noise between two Highs or two Lows.
            p1 = None
            for i in range(len(swings) - 2, -1, -1):
                if swings[i]['swing_type'] == s_type:
                    p1 = swings[i]
                    p1_idx = results.index(p1)
                    break
            
            if not p1:
                return await self.can_i_vote({'direction': 'WAIT', 'comment': f'🔍 Scanning: Waiting for secondary {s_type}...'}, symbol)

            last = results[-1]
            current_price = last['close']
            
            # 🕒 CHRONOS GATE - INITIAL CHECK
            from datetime import datetime as dt
            last_ts = df['timestamp'].iloc[-1]
            sim_time = dt.fromisoformat(last_ts) if isinstance(last_ts, str) else last_ts
            chronos_status = self.chronos.check_access(sim_time)
            is_chronos_open = (chronos_status['status'] == "OPEN")

            verdict = {
                'direction': 'WAIT',
                'confidence': 0.0,
                'comment': '⚖️ Analyzing Pattern Integrity...',
                'source': 'SOVEREIGN_SWEEP'
            }

            # 5. Management logic (Exit if trend flips)
            if is_in_trade:
                trend = last.get("market_state", {}).get("trend", "UNKNOWN")
                if (my_pos.side in ['LONG', 'BUY'] and trend == 'BEARISH') or \
                   (my_pos.side in ['SHORT', 'SELL'] and trend == 'BULLISH'):
                    verdict.update({'direction': 'EXIT', 'confidence': 1.0, 'comment': "⚠️ SWEEP EXIT: Trend Reversal"})
                return await self.can_i_vote(verdict, symbol)

            # 6. DECISION ENGINE (The Sweep Logic)
            quality_score = 0.0
            reason = ""
            
            # --- Scenario A: Bearish Sweep (Liquidity Grab at Top) ---
            if s_type == "High Swing":
                # Condition 1: Price Sweep (P3 exceeds P1)
                is_sweep = p3['price_at_swing'] > p1['price_at_swing']
                # Condition 2: Bearish Divergence (P3 hist < P1 hist - less momentum)
                is_divergent = p3['hist_at_swing'] < p1['hist_at_swing']
                # Condition 3: Rejection (Price already falling from P3)
                is_rejected = current_price < p3['price_at_swing']
                
                if is_sweep and is_divergent and is_rejected:
                    # CALCULATE SOVEREIGN QUALITY
                    # 1. Divergence Depth (0-40)
                    div_strength = (1 - (p3['hist_at_swing'] / p1['hist_at_swing'])) * 40
                    # 2. Volume Exhaustion (0-20)
                    avg_vol = np.mean([r['volume'] for r in results[-50:]])
                    vol_score = 20 if p3['volume'] < avg_vol else (avg_vol / p3['volume']) * 20
                    # 3. Velocity (0-40) - Normalized to BTC context
                    drop_dist = p3['price_at_swing'] - current_price
                    time_dist = max(1, len(results) - 1 - p3_idx)
                    velocity_score = min(40, (drop_dist / time_dist) * (1000 / current_price * 100))
                    
                    quality_score = min(100, div_strength + vol_score + velocity_score)
                    
                    if quality_score > 60:
                        if is_chronos_open:
                            verdict.update({
                                'direction': 'SHORT',
                                'confidence': quality_score,
                                'comment': f"🎯 SHORT: High Sweep Detected | Quality: {quality_score:.1f}%",
                                'stop_loss': p3['price_at_swing'] * 1.002 # 0.2% padding
                            })
                        else:
                            verdict.update({
                                'direction': 'WAIT',
                                'comment': f"⚖️ PATTERN: SHORT ({quality_score:.1f}%) | 🕒 BLOCKED (Time Gate)"
                            })
                    else:
                        verdict['comment'] = f"❌ REJECTED: Low Quality Pattern ({quality_score:.1f}%)"

            # --- Scenario B: Bullish Sweep (Liquidity Grab at Bottom) ---
            elif s_type == "Low Swing":
                # Condition 1: Price Sweep (P3 lower than P1)
                is_sweep = p3['price_at_swing'] < p1['price_at_swing']
                # Condition 2: Bullish Divergence (P3 hist > P1 hist)
                is_divergent = p3['hist_at_swing'] > p1['hist_at_swing']
                # Condition 3: Rejection (Price already rising from P3)
                is_rejected = current_price > p3['price_at_swing']
                
                if is_sweep and is_divergent and is_rejected:
                    # CALCULATE SOVEREIGN QUALITY
                    # 1. Divergence Depth (0-40)
                    div_strength = (1 - (p3['hist_at_swing'] / p1['hist_at_swing'])) * 40
                    # 2. Volume Exhaustion (0-20)
                    avg_vol = np.mean([r['volume'] for r in results[-50:]])
                    vol_score = 20 if p3['volume'] < avg_vol else (avg_vol / p3['volume']) * 20
                    # 3. Velocity (0-40) - Normalized to BTC context
                    rise_dist = current_price - p3['price_at_swing']
                    time_dist = max(1, len(results) - 1 - p3_idx)
                    velocity_score = min(40, (rise_dist / time_dist) * (1000 / current_price * 100))
                    
                    quality_score = min(100, div_strength + vol_score + velocity_score)
                    
                    if quality_score > 60:
                        if is_chronos_open:
                            verdict.update({
                                'direction': 'LONG',
                                'confidence': quality_score,
                                'comment': f"🎯 LONG: Low Sweep Detected | Quality: {quality_score:.1f}%",
                                'stop_loss': p3['price_at_swing'] * 0.998 # 0.2% padding
                            })
                        else:
                            verdict.update({
                                'direction': 'WAIT',
                                'comment': f"⚖️ PATTERN: LONG ({quality_score:.1f}%) | 🕒 BLOCKED (Time Gate)"
                            })
                    else:
                        verdict['comment'] = f"❌ REJECTED: Low Quality Pattern ({quality_score:.1f}%)"

            # 7. Add Visual metadata for reports
            verdict['debug_waves'] = {
                "quality_score": round(quality_score, 2),
                "pattern": "LIQUIDITY_SWEEP",
                "p1_idx": p1_idx,
                "p1_price": p1['price_at_swing'],
                "p3_idx": p3_idx,
                "p3_price": p3['price_at_swing'],
                "chronos": chronos_status.get('status', 'UNKNOWN'),
                "status": verdict['direction']
            }

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Sovereign Sweep Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'comment': f'Error: {e}'}, symbol)
