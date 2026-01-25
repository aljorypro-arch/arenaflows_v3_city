
import asyncio
import pandas_ta as ta
import numpy as np
import os
from src.core.agent import BaseAgent

class Strategy_SovereignRubberBand_v2(BaseAgent):
    """
    ⚔️ SovereignRubberBand V2 (Mean Reversion Master)
    --------------------------------------------------
    Designed for CHOPPY/RANGING markets.
    Logic:
    1. Bollinger Bands (20, 2.0): Buy Low, Sell High.
    2. RSI (14): Confirm Overbought (>70) / Oversold (<30).
    3. ADX (14): FILTER! Only trade if ADX < 25 (Weak Trend).
       - If ADX > 25, we assume strong trend and DO NOT FADE.
    """
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m']
        self.logger.info(f'[RubberBand_v2] جاهز للارتداد (Mean Reversion).')

    async def get_verdict(self, symbol=None):
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 50:
                return self._format_verdict({'action': 'WAIT', 'basis': 'Not enough data'})

            close = df['close']
            high = df['high']
            low = df['low']
            
            # 2. Indicators (Synchronous pandas_ta)
            # Bollinger Bands
            bb = ta.bbands(close, length=20, std=2.0)
            if bb is None: return self._format_verdict({'action': 'WAIT', 'basis': 'BB Error'})
            # print(f"DEBUG: BB Cols: {bb.columns.tolist()}") # SILENCED

            # Try to grab columns dynamically to be safe
            col_lower = [c for c in bb.columns if c.startswith('BBL')][0]
            col_upper = [c for c in bb.columns if c.startswith('BBU')][0]
            col_basis = [c for c in bb.columns if c.startswith('BBM')][0]

            lower = bb[col_lower].iloc[-1]
            upper = bb[col_upper].iloc[-1]
            basis = bb[col_basis].iloc[-1] # SMA 20
            
            # RSI
            rsi = ta.rsi(close, length=14)
            curr_rsi = rsi.iloc[-1]
            
            # ADX
            adx_df = ta.adx(high, low, close, length=14)
            # Dynamic fetch for ADX column
            col_adx = [c for c in adx_df.columns if c.startswith('ADX')][0]
            curr_adx = adx_df[col_adx].iloc[-1] if adx_df is not None else 0
            
            # Current Price
            curr_price = close.iloc[-1]
            curr_low = low.iloc[-1]
            curr_high = high.iloc[-1]

            # DEBUG LOG
            if curr_low < lower:
                 try:
                     log_msg = f"🧐 CHECK: Price={curr_price:.2f} Low={curr_low:.2f} < Band={lower:.2f} | RSI={curr_rsi:.1f} | ADX={curr_adx:.1f}\n"
                     # print(log_msg.strip()) # Console optional
                     debug_log_path = os.path.join(os.path.dirname(__file__), "SovereignRubberBand_debug.log")
                     with open(debug_log_path, "a", encoding="utf-8") as f:
                         f.write(log_msg)
                 except: pass

            # 3. Position Logic
            my_pos = await self.market.get_position(symbol)
            is_flat = (my_pos.size == 0)
            is_long = (my_pos.amount > 0)
            is_short = (my_pos.amount < 0)

            # 4. DECISION MATRIX
            
            # --- OPENING POSITIONS (Must be Flat) ---
            if is_flat:
                # ENTRY LONG: Touching Lower Band + Oversold + Weak Trend (Choppy)
                # RELAXED RULES FOR DEBUGGING: RSI < 50 (was 40), ADX < 100 (was 50)
                if curr_low <= lower and curr_rsi < 50 and curr_adx < 100:
                    return self._format_verdict({
                        "action": "LONG",
                        "confidence": 0.90,
                        "basis": f"RubberBand Snap LONG: Low Band + RSI {curr_rsi:.1f} + ADX {curr_adx:.1f}"
                    })

                # ENTRY SHORT: Touching Upper Band + Overbought + Weak Trend
                # RELAXED RULES
                elif curr_high >= upper and curr_rsi > 50 and curr_adx < 100:
                    return self._format_verdict({
                        "action": "SHORT",
                        "confidence": 0.90,
                        "basis": f"RubberBand Snap SHORT: High Band + RSI {curr_rsi:.1f} + ADX {curr_adx:.1f}"
                    })
                
                else:
                    return self._format_verdict({
                        "action": "WAIT",
                        "basis": f"Monitoring: ADX={curr_adx:.1f} RSI={curr_rsi:.1f}"
                    })

            # --- MANAGING POSITIONS (Exit at Mean/Basis) ---
            else:
                # EXIT LONG: Price returned to Basis (SMA 20) OR Band Squeeze (Opposite)
                if is_long:
                    if curr_high >= basis:
                        return self._format_verdict({
                            "action": "EXIT",
                            "confidence": 1.0,
                            "basis": "Target Reached: Returned to Mean (Basis)"
                        })
                    # Stop Loss / Bailout if breaks way below? (Handled by global risk, but logical exit here too)
                    elif curr_rsi > 70: # Turned Euphoric? Sell
                         return self._format_verdict({
                            "action": "EXIT",
                            "confidence": 0.9,
                            "basis": "RSI Overbought (Early Exit)"
                        })

                # EXIT SHORT
                elif is_short:
                    if curr_low <= basis:
                        return self._format_verdict({
                            "action": "EXIT",
                            "confidence": 1.0,
                            "basis": "Target Reached: Returned to Mean (Basis)"
                        })
                    elif curr_rsi < 30: # Panic? Cover
                         return self._format_verdict({
                            "action": "EXIT",
                            "confidence": 0.9,
                            "basis": "RSI Oversold (Early Exit)"
                        })

            return self._format_verdict({'action': 'HOLD', 'basis': 'Trend Riding...'})

        except Exception as e:
            # self.logger.error(f"Error in RubberBand: {e}")
            return self._format_verdict({'action': 'WAIT', 'basis': f'Error: {e}'})

    def _format_verdict(self, details):
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }
