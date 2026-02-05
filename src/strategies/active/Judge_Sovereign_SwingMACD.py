import asyncio
import uuid
from typing import Any, Dict, Optional, List
import datetime
from datetime import datetime as dt
import numpy as np
import logging

from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

logger = logging.getLogger(__name__)


class Judge_Sovereign_SwingMACD(BaseAgent):
    """
    👑⚡ Judge Sovereign SwingMACD - The Ultimate MACD Judge
    
    MISSION: Multi-layered decision making using ALL SwingMACD_Sovereign features:
    - MACD Crossovers (Basic signals)
    - Divergence Detection (Reversal signals)
    - Wave Analysis (Market structure)
    - Trap Detection (Avoid false signals)
    - Confidence Scoring (Filter weak signals)
    
    PHILOSOPHY:
    - Never trade on a single signal
    - Require confirmation from at least 2 sources
    - Avoid traps at all costs
    - Only trade high-confidence setups (> 0.6)
    
    ENTRY LOGIC:
    🟢 LONG:
        - MACD crosses above Signal
        - AND (Bullish Divergence OR Impulse Wave)
        - AND NOT in trap zone
        - AND Confidence > 0.6
    
    🔴 SHORT:
        - MACD crosses below Signal
        - AND (Bearish Divergence OR Strong Correction)
        - AND NOT in trap zone
        - AND Confidence > 0.6
    
    EXIT LOGIC:
    - Opposite crossover
    - OR Opposite divergence detected
    - OR Trap detected in current direction
    """

    async def setup(self) -> None:
        """Initialize the Sovereign SwingMACD engine with optimized settings"""
        self.vars = {}
        self.required_timeframes = ['5m']
        
        # Initialize SwingMACD_Sovereign with custom settings
        self.engine = SwingMACD_Sovereign(
            fast=12,
            slow=26,
            signal=9,
            divergence_lookback=3,  # Look back 3 swings for divergences
            confidence_weights={
                'histogram_strength': 0.35,  # Slightly higher weight
                'trend_consistency': 0.25,
                'wave_clarity': 0.25,
                'time_in_state': 0.15
            }
        )
        
        # Chronos Integration
        try:
            from src.agents.chronos_v3 import ChronosGate_V3
            self.chronos = ChronosGate_V3()
        except ImportError:
            self.chronos = None
            logger.warning("Chronos not available, trading 24/7")
        
        # State tracking
        self.last_crossover_direction = None
        self.last_analysis_time = None
        
        self.logger.info('👑⚡ Judge Sovereign SwingMACD INITIALIZED | Multi-Signal Confirmation Active')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        """
        Main verdict logic using all SwingMACD_Sovereign features
        """
        try:
            # 1️⃣ Get Data
            df = self.get_df()
            if df is None or len(df) < 50:
                return await self.can_i_vote({
                    'direction': 'WAIT',
                    'confidence': 0,
                    'comment': 'Insufficient Data'
                }, symbol)

            # 2️⃣ Calculate with ALL features enabled
            results = self.engine.calculate(
                df,
                output_format='dataclass',
                include_waves=True,
                include_divergence=True
            )
            
            if not results or 'candles' not in results:
                return await self.can_i_vote({
                    'direction': 'WAIT',
                    'confidence': 0,
                    'comment': 'Engine Calculation Failed'
                }, symbol)
            
            candles = results['candles']
            waves = results.get('waves', [])
            divergences = results.get('divergences', [])
            market_context = results.get('market_context')
            
            # 3️⃣ Get current state
            last_candle = candles[-1]
            prev_candle = candles[-2] if len(candles) > 1 else None
            
            current_price = last_candle['close']
            current_macd = last_candle['macd']
            current_signal = last_candle['signal']
            current_hist = last_candle['histogram']
            current_color = last_candle['color']
            
            # 4️⃣ Chronos Check (if not in trade)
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
            
            # 5️⃣ Detect Crossover
            crossover_signal = self._detect_crossover(last_candle, prev_candle)
            
            # 6️⃣ Analyze Divergences
            divergence_signal = self._analyze_divergences(divergences)
            
            # 7️⃣ Analyze Waves
            wave_signal = self._analyze_waves(waves, current_hist)
            
            # 8️⃣ Check for Traps
            trap_warning = self._check_traps(waves)
            
            # 9️⃣ Make Decision
            verdict = self._make_verdict(
                crossover_signal=crossover_signal,
                divergence_signal=divergence_signal,
                wave_signal=wave_signal,
                trap_warning=trap_warning,
                market_context=market_context,
                current_price=current_price,
                is_in_trade=is_in_trade,
                my_pos=my_pos
            )
            
            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"Judge SwingMACD Error: {e}", exc_info=True)
            return await self.can_i_vote({
                'direction': 'WAIT',
                'confidence': 0,
                'comment': f'Error: {str(e)[:100]}'
            }, symbol)

    def _detect_crossover(self, current: Dict, previous: Optional[Dict]) -> Dict:
        """Detect MACD crossovers"""
        if not previous:
            return {'direction': None, 'strength': 0}
        
        curr_macd = current['macd']
        curr_signal = current['signal']
        prev_macd = previous['macd']
        prev_signal = previous['signal']
        
        # Bullish crossover
        if prev_macd <= prev_signal and curr_macd > curr_signal:
            strength = abs(curr_macd - curr_signal)
            return {'direction': 'LONG', 'strength': strength, 'type': 'crossover'}
        
        # Bearish crossover
        elif prev_macd >= prev_signal and curr_macd < curr_signal:
            strength = abs(curr_macd - curr_signal)
            return {'direction': 'SHORT', 'strength': strength, 'type': 'crossover'}
        
        return {'direction': None, 'strength': 0}

    def _analyze_divergences(self, divergences: List) -> Dict:
        """Analyze divergences for strong reversal signals"""
        if not divergences:
            return {'direction': None, 'confidence': 0, 'type': None}
        
        # Filter high-confidence divergences (> 0.7)
        strong_divs = [d for d in divergences if d.confidence > 0.7]
        
        if not strong_divs:
            return {'direction': None, 'confidence': 0, 'type': None}
        
        # Get most recent strong divergence
        latest_div = strong_divs[-1]
        
        # Regular divergences = Reversal signals
        if 'REGULAR_BULLISH' in latest_div.divergence_type:
            return {
                'direction': 'LONG',
                'confidence': latest_div.confidence,
                'type': 'regular_divergence',
                'description': latest_div.description
            }
        elif 'REGULAR_BEARISH' in latest_div.divergence_type:
            return {
                'direction': 'SHORT',
                'confidence': latest_div.confidence,
                'type': 'regular_divergence',
                'description': latest_div.description
            }
        
        # Hidden divergences = Continuation signals (lower priority)
        elif 'HIDDEN_BULLISH' in latest_div.divergence_type:
            return {
                'direction': 'LONG',
                'confidence': latest_div.confidence * 0.8,  # Slightly lower weight
                'type': 'hidden_divergence',
                'description': latest_div.description
            }
        elif 'HIDDEN_BEARISH' in latest_div.divergence_type:
            return {
                'direction': 'SHORT',
                'confidence': latest_div.confidence * 0.8,
                'type': 'hidden_divergence',
                'description': latest_div.description
            }
        
        return {'direction': None, 'confidence': 0, 'type': None}

    def _analyze_waves(self, waves: List, current_hist: float) -> Dict:
        """Analyze wave structure for market context"""
        if not waves:
            return {'wave_type': None, 'strength': 0}
        
        # Get last wave
        last_wave = waves[-1]
        
        wave_strength = abs(last_wave.histogram_sum) / max(last_wave.duration(), 1)
        
        # Impulse wave (bullish) - histogram > 0
        if last_wave.wave_type == 'IMPULSE':
            return {
                'wave_type': 'IMPULSE',
                'direction': 'LONG',
                'strength': wave_strength,
                'duration': last_wave.duration()
            }
        
        # Correction wave (bearish) - histogram < 0
        elif last_wave.wave_type == 'CORRECTION':
            return {
                'wave_type': 'CORRECTION',
                'direction': 'SHORT',
                'strength': wave_strength,
                'duration': last_wave.duration()
            }
        
        return {'wave_type': None, 'strength': 0}

    def _check_traps(self, waves: List) -> Dict:
        """Check for trap candidates in recent waves"""
        if not waves:
            return {'is_trap': False, 'trap_score': 0, 'trap_direction': None}
        
        # Check last 2 waves for traps
        recent_waves = waves[-2:] if len(waves) >= 2 else waves
        
        for wave in reversed(recent_waves):
            if wave.is_trap_candidate and wave.trap_score > 0.7:
                # Determine trap direction
                trap_direction = 'LONG' if wave.wave_type == 'IMPULSE' else 'SHORT'
                
                return {
                    'is_trap': True,
                    'trap_score': wave.trap_score,
                    'trap_direction': trap_direction,
                    'retracement': wave.retracement_ratio
                }
        
        return {'is_trap': False, 'trap_score': 0, 'trap_direction': None}

    def _make_verdict(
        self,
        crossover_signal: Dict,
        divergence_signal: Dict,
        wave_signal: Dict,
        trap_warning: Dict,
        market_context: Any,
        current_price: float,
        is_in_trade: bool,
        my_pos: Any
    ) -> Dict:
        """
        Make final verdict based on all signals
        Requires confirmation from at least 2 sources
        """
        
        verdict = {
            'verdict_id': str(uuid.uuid4()),
            'version': 'SwingMACD_Sovereign',
            'signature': self.name,
            'direction': 'WAIT',
            'confidence': 0.0,
            'entry_price': current_price,
            'stop_loss': None,
            'take_profit': None,
            'comment': '',
            'meta': {
                'crossover': crossover_signal.get('direction'),
                'divergence': divergence_signal.get('type'),
                'wave': wave_signal.get('wave_type'),
                'trap_warning': trap_warning.get('is_trap')
            }
        }
        
        # Get market context confidence
        market_confidence = market_context.confidence if market_context else 0.5
        
        # 🟢 LONG LOGIC
        if self._check_long_entry(crossover_signal, divergence_signal, wave_signal, trap_warning, market_confidence):
            # Calculate final confidence
            signals_count = sum([
                1 if crossover_signal.get('direction') == 'LONG' else 0,
                1 if divergence_signal.get('direction') == 'LONG' else 0,
                1 if wave_signal.get('direction') == 'LONG' else 0
            ])
            
            # Weighted confidence
            final_confidence = (
                market_confidence * 0.4 +
                divergence_signal.get('confidence', 0.5) * 0.3 +
                min(wave_signal.get('strength', 0) * 10, 1.0) * 0.2 +
                (1.0 - trap_warning.get('trap_score', 0)) * 0.1
            )
            
            verdict['direction'] = 'LONG'
            verdict['confidence'] = min(final_confidence * 100, 98.0)
            verdict['comment'] = self._build_comment('LONG', crossover_signal, divergence_signal, wave_signal, signals_count)
        
        # 🔴 SHORT LOGIC
        elif self._check_short_entry(crossover_signal, divergence_signal, wave_signal, trap_warning, market_confidence):
            signals_count = sum([
                1 if crossover_signal.get('direction') == 'SHORT' else 0,
                1 if divergence_signal.get('direction') == 'SHORT' else 0,
                1 if wave_signal.get('direction') == 'SHORT' else 0
            ])
            
            final_confidence = (
                market_confidence * 0.4 +
                divergence_signal.get('confidence', 0.5) * 0.3 +
                min(wave_signal.get('strength', 0) * 10, 1.0) * 0.2 +
                (1.0 - trap_warning.get('trap_score', 0)) * 0.1
            )
            
            verdict['direction'] = 'SHORT'
            verdict['confidence'] = min(final_confidence * 100, 98.0)
            verdict['comment'] = self._build_comment('SHORT', crossover_signal, divergence_signal, wave_signal, signals_count)
        
        # 📊 Position Management
        if is_in_trade:
            verdict = self._manage_position(verdict, my_pos, current_price, crossover_signal, divergence_signal, trap_warning)
        
        # 🛡️ Final Safety Check
        if verdict['direction'] != 'WAIT' and verdict['confidence'] < 60:
            verdict['direction'] = 'WAIT'
            verdict['comment'] = f"⚠️ Low Confidence ({verdict['confidence']:.0f}%) - Waiting for stronger setup"
        
        return verdict

    def _check_long_entry(self, crossover, divergence, wave, trap, market_conf) -> bool:
        """Check if LONG entry conditions are met"""
        # Must have market confidence > 0.6
        if market_conf < 0.6:
            return False
        
        # Must NOT be in a bull trap zone
        if trap.get('is_trap') and trap.get('trap_direction') == 'LONG':
            return False
        
        # Count confirmations
        confirmations = 0
        
        # Crossover confirmation
        if crossover.get('direction') == 'LONG':
            confirmations += 1
        
        # Divergence confirmation (strong)
        if divergence.get('direction') == 'LONG' and divergence.get('confidence', 0) > 0.7:
            confirmations += 1
        
        # Wave confirmation
        if wave.get('direction') == 'LONG' and wave.get('strength', 0) > 0.1:
            confirmations += 1
        
        # Need at least 2 confirmations
        return confirmations >= 2

    def _check_short_entry(self, crossover, divergence, wave, trap, market_conf) -> bool:
        """Check if SHORT entry conditions are met"""
        if market_conf < 0.6:
            return False
        
        if trap.get('is_trap') and trap.get('trap_direction') == 'SHORT':
            return False
        
        confirmations = 0
        
        if crossover.get('direction') == 'SHORT':
            confirmations += 1
        
        if divergence.get('direction') == 'SHORT' and divergence.get('confidence', 0) > 0.7:
            confirmations += 1
        
        if wave.get('direction') == 'SHORT' and wave.get('strength', 0) > 0.1:
            confirmations += 1
        
        return confirmations >= 2

    def _build_comment(self, direction: str, crossover, divergence, wave, signals_count) -> str:
        """Build descriptive comment for the verdict"""
        parts = []
        
        emoji = "🚀" if direction == "LONG" else "📉"
        parts.append(f"{emoji} {direction} Setup ({signals_count} confirmations)")
        
        if crossover.get('direction') == direction:
            parts.append("Crossover")
        
        if divergence.get('direction') == direction:
            div_type = divergence.get('type', 'divergence')
            parts.append(f"{div_type.replace('_', ' ').title()}")
        
        if wave.get('direction') == direction:
            wave_type = wave.get('wave_type', 'wave')
            parts.append(f"{wave_type} Wave")
        
        return " + ".join(parts)

    def _manage_position(self, verdict, my_pos, current_price, crossover, divergence, trap):
        """Manage existing position"""
        side = "LONG" if my_pos.size > 0 else "SHORT"
        pnl = ((current_price - my_pos.entry_price) / my_pos.entry_price) * 100 * (1 if side == "LONG" else -1)
        
        # Exit on opposite crossover
        if crossover.get('direction') and crossover.get('direction') != side:
            verdict['direction'] = "EXIT"
            verdict['comment'] = f"🔄 EXIT: Opposite Crossover (PnL: {pnl:+.2f}%)"
            return verdict
        
        # Exit on opposite divergence
        if divergence.get('direction') and divergence.get('direction') != side and divergence.get('confidence', 0) > 0.7:
            verdict['direction'] = "EXIT"
            verdict['comment'] = f"🔄 EXIT: Strong Opposite Divergence (PnL: {pnl:+.2f}%)"
            return verdict
        
        # Exit on trap detection
        if trap.get('is_trap') and trap.get('trap_direction') == side and trap.get('trap_score', 0) > 0.7:
            verdict['direction'] = "EXIT"
            verdict['comment'] = f"💀 EXIT: Trap Detected (Score: {trap['trap_score']:.2f}, PnL: {pnl:+.2f}%)"
            return verdict
        
        # Hold position
        verdict['direction'] = 'WAIT'
        verdict['comment'] = f"✋ HOLD {side} (PnL: {pnl:+.2f}%)"
        
        return verdict
