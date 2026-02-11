# ==============================================================================
# ⚖️ JUDGE SOVEREIGN FUSION - THE SUPREME COURT
# ==============================================================================
# The Executive Authority that translates Fusion Intelligence into Action.
#
# Depends on:
#   - SwingMACD_Fusion (The Engine)
#
# Verdicts:
#   - BUY / SELL (Entry)
#   - HOLD (Wait)
#   - EXIT (Close)
# ==============================================================================

import logging
import pandas as pd
from datetime import datetime
from typing import Dict, Optional, Tuple

try:
    from ...libraries.indicators.swingmacd.swingmacd_fusion import SwingMACD_Fusion, FusionDecision
except ImportError:
    import sys
    import os
    # Fix import path for reliability
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
    from src.libraries.indicators.swingmacd.swingmacd_fusion import SwingMACD_Fusion, FusionDecision

from src.core.agent import BaseAgent

# Setup Logger
logger = logging.getLogger(__name__)

class Judge_Sovereign_Fusion(BaseAgent):
    """
    القاضي السيادي المدمج (Judge Fusion)
    
    ياخذ القرار "الهولوغرافي" من المحرك المدمج ويحوله إلى أمر تنفيذي.
    """
    
    def __init__(self, name: str, bus: Optional[object] = None):
        super().__init__(name, bus)
        logger.info("⚖️ Initializing Judge Sovereign Fusion...")
        self.engine = SwingMACD_Fusion()
        self.current_trade = None
        self.candles_buffer: Dict[str, List[Dict]] = {} # symbol -> list of candle dicts
        self.min_required_candles = 50
        
        # Subscribe to market data if bus is available
        if self.bus:
            self.bus.subscribe("market.ohlcv", self.on_market_data)
            logger.info("📡 Judge subscribed to market.ohlcv")
            
        logger.info("✅ Judge Ready for Session")

    async def on_market_data(self, event):
        """Update internal candle buffer from bus events."""
        try:
            payload = event.payload
            symbol = payload.get("symbol")
            timeframe = payload.get("timeframe")
            
            # We focus on the timeframe the user wants (e.g. 15m)
            # For now, let's just buffer everything by key "SYMBOL_TIMEFRAME"
            if not symbol or not timeframe: return

            key = f"{symbol}_{timeframe}"
            
            if key not in self.candles_buffer:
                self.candles_buffer[key] = []
            
            # Update logic: 
            # If payload has 'is_history', it's a backfill chunk or single history candle.
            # If 'is_closed', it's a confirmed closed candle.
            # For Fusion Engine, we prefer COMPLETED candles.
            
            # Simplified buffer management:
            # Append if new timestamp, update if same.
            
            candle = {
                "timestamp": pd.to_datetime(payload["timestamp"]),
                "open": payload["open"],
                "high": payload["high"],
                "low": payload["low"],
                "close": payload["close"],
                "volume": payload["volume"]
            }
            
            buffer = self.candles_buffer[key]
            
            # Check last candle to avoid duplicates
            if buffer and buffer[-1]["timestamp"] == candle["timestamp"]:
                buffer[-1] = candle
            else:
                buffer.append(candle)
                
            # Keep size manageable
            if len(buffer) > 500:
                self.candles_buffer[key] = buffer[-500:]
                
        except Exception as e:
            logger.error(f"Judge Data Update Error: {e}")

    async def get_verdict(self, market_data: Dict, **kwargs) -> Dict:
        """
        Verdict generation using internal buffered data.
        """
        symbol = "BTCUSDT" # Default or extract from market_data if possible
        
        # Try to infer symbol from arguments or context
        if isinstance(market_data, str):
            symbol = market_data
        elif isinstance(market_data, dict) and "BTCUSDT" in market_data:
             # This is likely the 'prices' dict from Council
             symbol = "BTCUSDT" # Valid assumption for single-asset focus or pass via kwargs
        
        # Determine timeframe - defaulting to 15m as per Fusion setup
        timeframe = "15m" 
        key = f"{symbol}_{timeframe}"
        
        buffer = self.candles_buffer.get(key, [])
        
        if len(buffer) < self.min_required_candles:
             return {
                "direction": "WAIT",
                "comment": f"Constructing Logic Matrix... ({len(buffer)}/{self.min_required_candles} candles for {key})",
                "debug_waves": {}
             }
             
        # Convert buffer to DataFrame
        df = pd.DataFrame(buffer)
        df.set_index("timestamp", inplace=True)
        df.sort_index(inplace=True)
        
        # 1. Consult the Engine
        # Run CPU-bound calculation in a separate thread to keep the bus responsive
        import asyncio
        decision: FusionDecision = await asyncio.to_thread(self.engine.calculate, df)
        
        # 2. Translate to Verdict for V3 System
        verdict = {
            "direction": "WAIT",
            "comment": f"Fusion: {decision.signal} (Conf: {decision.confidence:.1f}%) | Wave: {decision.wave_context}",
            "debug_waves": {}
        }
        
        stop_loss = 0.0
        take_profit = 0.0
        
        # 3. Analyze Decision for Action
        if decision.signal in ["STRONG_BUY", "BUY"]:
            verdict["direction"] = "BUY"
            verdict["comment"] = f"FUSION BUY | {decision.primary_trend} | {decision.wave_context}"
            
            stop_loss = decision.price * 0.985
            take_profit = decision.next_target if decision.next_target else decision.price * 1.03
                
        elif decision.signal in ["STRONG_SELL", "SELL"]:
            verdict["direction"] = "SELL"
            verdict["comment"] = f"FUSION SELL | {decision.primary_trend} | {decision.wave_context}"
            
            stop_loss = decision.price * 1.015
            take_profit = 2 * decision.price - decision.next_target if decision.next_target else decision.price * 0.97
        
        elif decision.signal == "EXIT":
            verdict["direction"] = "EXIT"
            verdict["comment"] = f"SOVEREIGN EXIT | Bullish Divergence Protection | {decision.wave_context}"
        
        elif decision.signal == "HOLD":
            verdict["direction"] = "HOLD"
            verdict["comment"] = f"SOVEREIGN HOLD | Wave 3 Impulse | Conf: {decision.confidence:.1f}%"
        
        elif decision.signal == "WAIT":
             verdict["direction"] = "WAIT"
             verdict["comment"] = f"SOVEREIGN WAIT | Low Confidence/Market Chop | {decision.wave_context}"
        
        # Add risk/meta
        verdict["stop_loss"] = stop_loss
        verdict["take_profit"] = take_profit
        verdict["confidence"] = decision.confidence
        verdict["meta"] = {
             "trend": decision.primary_trend,
             "wave": decision.wave_context,
             "intent": decision.market_intent
        }

        return verdict

    def assess_risk(self, decision: FusionDecision) -> str:
        """
        تقييم المخاطرة
        """
        if decision.confidence > 85:
            return "LOW_RISK"
        elif decision.confidence > 70:
            return "MEDIUM_RISK"
        else:
            return "HIGH_RISK"
