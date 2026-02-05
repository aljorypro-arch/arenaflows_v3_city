import asyncio
import uuid
from typing import Any, Dict, Optional, List
import datetime
from datetime import datetime as dt
import numpy as np

from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10

class Judge_Sovereign_MathV4(BaseAgent):
    """
    ⚔️ Judge Sovereign Math V4 (The Range Breakout Sniper)
    
    MISSION: Avoid "Math Impulsiveness" by requiring price to break 
    the last known swing range before committing to a trade.
    
    LOGIC (Sovereign Order):
    1. Identify LAST High Swing and LAST Low Swing.
    2. Define Range: [Low_Swing, High_Swing].
    3. If Price inside Range -> WAIT (Consolidation).
    4. If Price > High_Swing + Color is GREEN -> LONG.
    5. If Price < Low_Swing + Color is RED -> SHORT.
    """

    async def setup(self) -> None:
        self.vars = {}
        self.required_timeframes = ['5m']
        self.engine = SwingMACD_v10()
        
        # Chronos Integration
        try:
            from src.agents.chronos_v3 import ChronosGate_V3
            self.chronos = ChronosGate_V3()
        except ImportError:
            self.chronos = None
            
        self.logger.info(f'[MathV4] RANGE SNIPER INITIALIZED | 🏛️ Sovereign Math Protocol')

    async def get_verdict(self, symbol: Optional[str] = None, my_pos: Optional[Any] = None) -> Dict[str, Any]:
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 50:
                 return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data'}, symbol)

            # 2. Get Market State from Engine
            results = self.engine.calculate(df)
            if not results:
                return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Engine Calculation Failed'}, symbol)
            
            last_item = results[-1]
            current_price = last_item['close']
            current_color = last_item['color'] # #26a69a (Strong Green), #b2dfdb (Weak Green), #ef5350 (Strong Red), #ffcdd2 (Weak Red)
            is_green = current_color in ["#26a69a", "#b2dfdb"]
            is_red = current_color in ["#ef5350", "#ffcdd2"]
            
            # 3. Find Last Swings
            last_high_swing = None
            last_low_swing = None
            
            for item in reversed(results[:-1]):
                if item['swing_type'] == "High Swing" and last_high_swing is None:
                    last_high_swing = item['price_at_swing']
                if item['swing_type'] == "Low Swing" and last_low_swing is None:
                    last_low_swing = item['price_at_swing']
                
                if last_high_swing and last_low_swing:
                    break
            
            if not last_high_swing or not last_low_swing:
                return await self.can_i_vote({
                    'direction': 'WAIT', 
                    'confidence': 30, 
                    'comment': f"Searching for Swings... (H:{last_high_swing}, L:{last_low_swing})"
                }, symbol)

            # 4. Chronos Check (Simulation Security)
            # 🕒 Only if NOT in trade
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

            # 5. VERDICT LOGIC: RANGE BREAKOUT
            verdict = {
                'verdict_id': str(uuid.uuid4()),
                'version': 'v4',
                'signature': self.name,
                'direction': 'WAIT',
                'confidence': 0.0,
                # 'timestamp': df['timestamp'].iloc[-1],
                'entry_price': current_price,
                'stop_loss': None,
                'take_profit': None,
                'comment': f"⌛ IN RANGE: [{last_low_swing:.2f} - {last_high_swing:.2f}] | Price: {current_price:.2f}",
                'meta': {'range_high': last_high_swing, 'range_low': last_low_swing}
            }

            # 🟢 LONG BREAKOUT
            if current_price > last_high_swing:
                if is_green:
                    verdict['direction'] = 'LONG'
                    verdict['confidence'] = 98.0
                    verdict['comment'] = f"🚀 BREAKOUT UP: Price({current_price:.2f}) > High({last_high_swing:.2f}) | 🟩 Context: Bullish"
                else:
                    verdict['comment'] = f"👁️ Fakeout? Price > High but Color is not Green. Waiting..."

            # 🔴 SHORT BREAKOUT
            elif current_price < last_low_swing:
                if is_red:
                    verdict['direction'] = 'SHORT'
                    verdict['confidence'] = 98.0
                    verdict['comment'] = f"📉 BREAKOUT DOWN: Price({current_price:.2f}) < Low({last_low_swing:.2f}) | 🟥 Context: Bearish"
                else:
                    verdict['comment'] = f"👁️ Fakeout? Price < Low but Color is not Red. Waiting..."

            # 6. Position Management (Preserving Logic)
            if is_in_trade:
                side = "LONG" if my_pos.size > 0 else "SHORT"
                pnl = ((current_price - my_pos.entry_price) / my_pos.entry_price) * 100 * (1 if side == "LONG" else -1)
                
                # Exit if a reversal breakout happens in the opposite direction
                if side == "LONG" and verdict['direction'] == "SHORT":
                    verdict['direction'] = "EXIT"
                    verdict['comment'] = f"🔄 REVERSAL EXIT: Short Breakout detected while in LONG"
                elif side == "SHORT" and verdict['direction'] == "LONG":
                    verdict['direction'] = "EXIT"
                    verdict['comment'] = f"🔄 REVERSAL EXIT: Long Breakout detected while in SHORT"
                
                # Take Profit logic if needed (Optional, user didn't specify, but good practice)
                elif pnl > 5.0:
                    # Check for exhaustion or just take profit? User said "leave his trapping as is"
                    # But if we are in Range Breakout, we hold as long as we are above/below the breakout level.
                    pass 

            return await self.can_i_vote(verdict, symbol)

        except Exception as e:
            self.logger.error(f"MathV4 Error: {e}")
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
