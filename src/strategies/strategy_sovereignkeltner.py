import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignKeltner(BaseAgent):
    """
    SovereignKeltner (The Warden) - Volatility Breakout Judge.
    Logic:
    - Uses Keltner Channels (EMA 20 +/- 2 * ATR 20).
    - BUY when Price closes ABOVE Upper Channel (Momentum Breakout).
    - SELL when Price closes BELOW Lower Channel (Momentum Drop).
    - EXIT when Price reverts to the EMA 20 (Mean Reversion/Exhaustion).
    """
    async def setup(self):
        self.vars = {
            "last_signal": "NEUTRAL",
            "symbol": "BTCUSDT"
        }
        self.required_timeframes = ['5m'] # Adjusted for User Pref
        self.logger.info(f'[SovereignKeltner] The Warden is watching the gates.')

    async def get_verdict(self, symbol=None):
        if not symbol: symbol = self.vars["symbol"]
        
        # 1. Fetch Data
        df = self.get_df()
        if len(df) < 50: return self._format_verdict({"action": "WAIT", "basis": "Insufficient Data"})

        # 2. Calculate Indicators
        ema_mid = await self.ta.ema(df, 20)
        atr_val = await self.ta.atr(df, 20)
        
        if ema_mid == 0 or atr_val == 0:
             return self._format_verdict({"action": "WAIT", "basis": "Indicator Error"})

        upper_band = ema_mid + (atr_val * 2.5) # Balanced for 5m
        lower_band = ema_mid - (atr_val * 2.5)
        
        close = df['close'].iloc[-1]
        
        # 3. Logic Core
        # Current Position Check
        my_pos = await self.market.get_position(symbol)
        
        action = "WAIT"
        confidence = 0.0
        motive = ""

        # Entry Logic
        if my_pos is None or my_pos.size == 0:
            if close > upper_band:
                action = "BUY"
                confidence = 0.85
                motive = "Warden Long: Volatility Breakout (Close > KW Upper)"
            elif close < lower_band:
                action = "SELL"
                confidence = 0.85
                motive = "Warden Short: Volatility Breakout (Close < KW Lower)"
            else:
                motive = "Warden Wait: In Range"
                
        # Exit Logic (Mean Reversion)
        else:
            # If Long, Exit if we touch/cross below EMA (Mean)
            if my_pos.size > 0:
                if close < ema_mid:
                    action = "EXIT"
                    confidence = 0.90
                    motive = "Warden Exit: Reverted to Mean (EMA 20)"
                else:
                    action = "HOLD"
                    motive = "Warden Hold: Riding Momentum"
            
            # If Short, Exit if we touch/cross above EMA (Mean)
            elif my_pos.size < 0:
                if close > ema_mid:
                    action = "EXIT"
                    confidence = 0.90
                    motive = "Warden Exit: Reverted to Mean (EMA 20)"
                else:
                    action = "HOLD"
                    motive = "Warden Hold: Riding Momentum"

        # 4. Result
        return self._format_verdict({
            "action": action,
            "confidence": confidence * 100,
            "basis": motive
        })

    def _format_verdict(self, details):
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }
