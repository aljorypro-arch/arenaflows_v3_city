import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignStructure(BaseAgent):
    """
    SovereignStructure (The Architect) - Price Action Judge.
    Logic:
    - Identifies Key Levels: Highest High (Resistance) & Lowest Low (Support) of last 20 candles.
    - BUY when Price BREAKS Constraint (Close > High).
    - SELL when Price BREAKS Support (Close < Low).
    - Conservative EXIT: Trailing Stop logic or Re-entry into range.
    """
    async def setup(self):
        self.vars = {
            "symbol": "BTCUSDT"
        }
        self.required_timeframes = ['5m'] # Adjusted for User Pref
        self.logger.info(f'[SovereignStructure] The Architect is analyzing the blueprints.')

    async def get_verdict(self, symbol=None):
        if not symbol: symbol = self.vars["symbol"]
        
        df = self.get_df()
        if len(df) < 30: return self._format_verdict({"action": "WAIT", "basis": "Insufficient Data"})

        # 1. Identify Structure (Don't include the *current* candle in the High/Low finding to avoid repainting/false positives)
        # Look back 20 candles starting from previous one
        lookback = 20
        # data subset excluding last candle
        subset = df.iloc[-(lookback+1):-1] 
        
        resistance = subset['high'].max()
        support = subset['low'].min()
        
        close = df['close'].iloc[-1]
        
        # 2. Logic Core
        my_pos = await self.market.get_position(symbol)
        
        action = "WAIT"
        confidence = 0.0
        motive = ""

        if my_pos is None or my_pos.size == 0:
            if close > resistance:
                action = "BUY"
                confidence = 0.80
                motive = f"Architect Long: Break of Structure (Close {close:.2f} > Res {resistance:.2f})"
            elif close < support:
                action = "SELL"
                confidence = 0.80
                motive = f"Architect Short: Break of Structure (Close {close:.2f} < Sup {support:.2f})"
            else:
                 motive = f"Architect Wait: Inside Structure ({support:.2f} - {resistance:.2f})"
        
        else:
            # Trailing Stop Management / Structure Re-entry
            # If Long, Exit if acts weak (falls below mid-range of breakout?)
            # Simplified: Exit if we fall below the *current* 20-period Low (Trailing Support)
            current_support = df['low'].rolling(10).min().iloc[-1]
            current_resistance = df['high'].rolling(10).max().iloc[-1]
            
            if my_pos.size > 0:
                 if close < current_support:
                     action = "EXIT"
                     confidence = 0.90
                     motive = "Architect Exit: Structure Failure (New Low)"
                 else:
                     action = "HOLD"
                     motive = "Architect Hold: Structure Intact"
            
            elif my_pos.size < 0:
                if close > current_resistance:
                    action = "EXIT"
                    confidence = 0.90
                    motive = "Architect Exit: Structure Failure (New High)"
                else:
                    action = "HOLD"
                    motive = "Architect Hold: Structure Intact"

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
