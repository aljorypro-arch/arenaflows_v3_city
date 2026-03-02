import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v4 import SwingMACD_Sovereign_V4, MarketContext
from src.libraries.indicators.TrendEngine.sovereign_trend_engine import SovereignTrendEngine
from src.libraries.indicators.uranus.uranus_v2 import UranusLibrary

from src.strategies.active.sus_interpreter import (
    SignalInterpreter,
    TrendEngineData,
    UranusData,
    UranusSignal,
    Verdict
)

# ==============================================================================
# 👑🛡️ SUS_Judge (SwingMACD + URANUS + SovereignTrendEngine)
# The Ultimate Trident of the Sovereign City
# ==============================================================================

class Strategy_Judge_SUS_Supreme_V1(BaseAgent):
    """
    ⚔️ 👑 SUS Judge (Supreme S.U.S.)
    
    Combines:
    1. SwingMACD (Spatial & Fatigue awareness)
    2. URANUS (X-Ray institutional flow: FVG & BOS)
    3. SovereignTrendEngine (The ultimate judging mind and MTF alignment)
    """

    async def setup(self):
        self.logger = logging.getLogger(f"ArenaFlows.Agent.{self.name}")
        self.swing_macd = SwingMACD_Sovereign_V4()
        self.uranus = UranusLibrary()
        self.trend_engine = SovereignTrendEngine()
        self.interpreter = SignalInterpreter()
        
        # Judicial Memory
        self.judicial_bias = "NEUTRAL"
        self.last_reversal_event = "NONE"
        
        self.logger.info("🛡️ SUS Judge Initialized: The Trident is Ready (SwingMACD + URANUS + TrendEngine).")

    def _convert_bias_to_numeric(self, context: MarketContext) -> float:
        """Sovereign Precision Bias Mapping for Trend Engine"""
        numeric_bias = 0.0
        if context.bias == "BULLISH":
            numeric_bias = 1.0
        elif context.bias == "BEARISH":
            numeric_bias = -1.0
        elif context.bias == "CONTINUATION":
            numeric_bias = 1.0 if context.trend == "BULLISH" else -1.0
        elif context.bias in ["PULLBACK", "WEAKENING"]:
            numeric_bias = -0.5 if context.trend == "BULLISH" else 0.5
        elif context.bias == "REVERSAL_LIKELY":
            numeric_bias = -1.0 if context.trend == "BULLISH" else 1.0
        return numeric_bias

    def _process_timeframe(self, df: pd.DataFrame, is_base: bool = False) -> Optional[pd.DataFrame]:
        """Sovereign Engine Pipeline for a given timeframe"""
        if df is None or len(df) < 50:
            return None
            
        df = df.copy()
        
        # 1. SwingMACD Analytics
        sm_results = self.swing_macd.calculate(df, output_format='dataclass')
        swings = sm_results.get('swings', [])
        
        df['bias'] = 0.0
        df['fatigue_index'] = 0.0
        df['fvg'] = 0
        df['bos'] = 0
        df['chop_state'] = 0
        
        for i in range(len(df)):
            idx = df.index[i]
            
            # SwingMACD features
            current_swings = [s for s in swings if s.index <= i]
            if len(current_swings) >= 2:
                context = self.swing_macd._derive_market_state(current_swings)
                df.at[idx, 'bias'] = self._convert_bias_to_numeric(context)
                df.at[idx, 'fatigue_index'] = context.fatigue_index
                df.at[idx, 'swing_state'] = context.state
                
                if "COIL" in context.sovereign_alert:
                    df.at[idx, 'chop_state'] = 1

        # 2. Uranus Analytics (Only applied heavily on base timeframe to save computation, or all if requested)
        # For maximum precision, we apply URANUS to the timeframe to find FVG/BOS.
        if is_base:
            # We must process Uranus candle by candle to keep chronological integrity
            self.uranus = UranusLibrary() # Reset state
            for i in range(len(df)):
                idx = df.index[i]
                events = self.uranus.process_candle(df, i)
                
                # Check for BOS or MSS in events
                bos_event = next((e for e in events if e.type in ["BOS", "MSS"]), None)
                if bos_event:
                    df.at[idx, 'bos'] = 1 if bos_event.direction == "UP" else -1
                    
                # Check for FVG manually using internal method since UranusLibrary doesn't emit it as an event, it saves it as a Zone
                fvg_zone = self.uranus._detect_fvg(df, i)
                if fvg_zone:
                    df.at[idx, 'fvg'] = 1 if fvg_zone.subtype == "BULLISH" else -1

        # 3. Sovereign Trend Engine
        df = self.trend_engine.detect_regime(df)
        return df

    async def get_verdict(self, symbol: str = None, my_pos: Dict = None, **kwargs) -> Dict:
        position = my_pos or kwargs.get('position', {})
        current_side = position.get('side', 'NONE')
        symbol = symbol or "BTCUSDT"
        
        from src.court2.data_warehouse import warehouse
        
        # 1. Base 15m Data
        df_15m_raw = warehouse.get_df(symbol, "15m")
        if df_15m_raw is None or len(df_15m_raw) < 100:
            return await self._format_verdict({"action": "HOLD", "reason": "Warmup (Need 100+ 15m candles)...", "is_sideways": True})

        # 2. MTF Aggregation Engine (1H & 4H)
        agg_rules = {'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'sum'}
        df_1h_raw = df_15m_raw.resample('1h').agg(agg_rules).dropna()
        df_4h_raw = df_15m_raw.resample('4h').agg(agg_rules).dropna()

        # 3. Apply Trident Pipeline to all Timeframes
        df_15m = self._process_timeframe(df_15m_raw, is_base=True)
        df_1h = self._process_timeframe(df_1h_raw)
        df_4h = self._process_timeframe(df_4h_raw)
        
        # 4. Sovereign Alignment Protocol (MTF Evaluation)
        confluence_dict = {
            '15m': df_15m,
            '1h': df_1h,
            '4h': df_4h
        }
        
        alignment = self.trend_engine.evaluate_confluence(confluence_dict)
        align_state = alignment['state']
        align_score = alignment['score']
        
        
        base_last = df_15m.iloc[-1]
        
        # 5. Extract Data for SignalInterpreter
        te_data = TrendEngineData(
            candle_idx=len(df_15m_raw) - 1,
            timestamp=str(base_last.name),
            open=float(base_last['open']),
            high=float(base_last['high']),
            low=float(base_last['low']),
            close=float(base_last['close']),
            volume=float(base_last['volume']),
            bias=float(base_last.get('bias', 0.0)),
            fatigue_index=float(base_last.get('fatigue_index', 0.0)),
            fvg=int(base_last.get('fvg', 0)),
            bos=int(base_last.get('bos', 0)),
            chop_state=int(base_last.get('chop_state', 0)),
            HH=bool(base_last.get('HH', False)),
            HL=bool(base_last.get('HL', False)),
            LH=bool(base_last.get('LH', False)),
            LL=bool(base_last.get('LL', False)),
            structure_strength=float(base_last.get('structure_strength', 0.0)),
            volatility=float(base_last.get('volatility', 0.0)),
            volume_factor=float(base_last.get('volume_factor', 0.0)),
            trend_score=float(base_last.get('trend_score', 0.0)),
            regime=str(base_last.get('regime', 'SIDEWAYS')),
            direction=str(base_last.get('direction', 'FLAT'))
        )

        ur_signals = []
        for zone in self.uranus.active_zones:
            if not zone.mitigated:
                ur_signals.append(UranusSignal(
                    type=zone.type.name,
                    subtype=zone.subtype,
                    id=zone.id,
                    top=float(zone.top),
                    bottom=float(zone.bottom),
                    mitigated=zone.mitigated
                ))
                
        # Also add any immediate structural breaks from the last candle
        for ev in self.uranus.events:
            if ev.index == len(df_15m_raw) - 1:
                ur_signals.append(UranusSignal(
                    type=ev.type,
                    direction=ev.direction,
                    description=ev.description
                ))
                
        ur_data = UranusData(
            candle_idx=len(df_15m_raw) - 1,
            timestamp=str(base_last.name),
            signals=ur_signals
        )
        
        existing_verdict = "BUY" if current_side == "LONG" else "SELL" if current_side == "SHORT" else "WAIT"
        
        # 6. Execute Sovereign Interpretation
        result = self.interpreter.interpret(te_data, ur_data, existing_verdict)
        
        # Map back to standard action
        action_map = {
            Verdict.BUY: "BUY",
            Verdict.SELL: "SELL",
            Verdict.WAIT: "HOLD"
        }
        
        action = action_map[result.verdict]
        
        # Exit rules overrides
        if current_side == "LONG" and (action == "SELL" or base_last.get('fatigue_index', 0) > 0.70):
            action = "SELL"
            result.reason = "EXIT SIGNAL (Fatigue/Reversal)"
        elif current_side == "SHORT" and (action == "BUY" or base_last.get('fatigue_index', 0) > 0.70):
            action = "BUY"
            result.reason = "EXIT SIGNAL (Fatigue/Reversal)"
            
        return await self._format_verdict({
            "action": action,
            "reason": f"[{result.direction.value} {result.confidence*100:.0f}%] {result.reason} | {', '.join(result.warnings)}",
            "confidence": result.confidence,
            "is_sideways": base_last.get('regime') == 'SIDEWAYS'

        }, symbol)

    async def _format_verdict(self, details: Dict, symbol: str = None) -> Dict:
        """Sovereign Standard Output formatting"""
        action = details.get("action", "HOLD")
        return {
            "origin": self.name,
            "symbol": symbol,
            "direction": action,
            "action": action,
            "confidence": details.get("confidence", 0.5),
            "comment": details.get("reason", "No reason provided."),
            "reason": details.get("reason", "No reason provided."),
            "is_exit": "EXIT" in details.get("reason", ""),
            "metadata": {
                "source": "Sovereign Trend Engine (SUS)",
                "is_sideways": details.get("is_sideways", False)
            }
        }
