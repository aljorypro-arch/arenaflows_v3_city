
import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignHunterPure(BaseAgent):
    """
    Sovereign Zen (Simplicity):
    Trigger: Heiken Ashi Color Flip.
    No other filters.
    """
    async def setup(self):
        self.vars = {
            "last_ha_color": None, # 'GREEN' or 'RED'
        }
        self.required_timeframes = ['15m']
        self.logger.info(f'[SovereignHunterPure] ZEN MODE: Simplicity. Riding the HA Flip.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        # MANUAL SYNC FIX: Ensure local buffer is updated even if 'run()' wasn't called
        await self.on_market_ohlcv_sync(event)
        
        df = self.get_df()
        # DEBUG: Check if alive
        # print(f"DEBUG: {self.name} Tick | DF Len: {len(df)}")
        
        if len(df) < 5: 
            # print(f"DEBUG: {self.name} Insufficient Data: {len(df)}")
            return

        # 1. HA Calculation
        df_ha = df.copy()
        df_ha['ha_close'] = (df_ha['open'] + df_ha['high'] + df_ha['low'] + df_ha['close']) / 4
        # Vectorized approx
        df_ha['ha_open'] = (df_ha['open'].shift(1) + df_ha['close'].shift(1)) / 2 
        
        current_ha_close = df_ha['ha_close'].iloc[-1]
        current_ha_open = df_ha['ha_open'].iloc[-1]
        
        current_color = 'GREEN' if current_ha_close > current_ha_open else 'RED'
        
        # DEBUG
        # if self.vars["last_ha_color"] and self.vars["last_ha_color"] != current_color:
        #    print(f"DEBUG: {self.name} HA FLIP DETECTED! {self.vars['last_ha_color']} -> {current_color}")

        # 2. ZEN TRIGGER: Only on Color Flip
        
        # Initialize color if None (first run)
        if self.vars["last_ha_color"] is None:
             self.vars["last_ha_color"] = current_color
             print(f"DEBUG: {self.name} Initialized Color: {current_color}")
             return

        if self.vars["last_ha_color"] != current_color:
            print(f"DEBUG: {self.name} FIRING! HA Flip {self.vars['last_ha_color']} -> {current_color}")
            
            # Update State immediately to prevent spam
            self.vars["last_ha_color"] = current_color
            
            # Fire Intent
            confidence = 0.85 # High confidence in Trend Change
            action = "BUY" if current_color == 'GREEN' else "SELL"
            motive = f"Zen Hunter: HA Flip to {current_color}"
            
            await self.emit_intent({
                "action": action, 
                "symbol": "BTCUSDT", 
                "confidence": confidence, 
                "basis": motive
            })

    async def emit_intent(self, details):
        if 'timestamp' not in details:
            timestamps = self.ohlcv_data.get('timestamp', [])
            if timestamps and len(timestamps) > 0:
                details['timestamp'] = timestamps[0]
            else:
                from datetime import datetime
                details['timestamp'] = datetime.now().isoformat()
        await self.emit('court.intent', details)

    async def emit_veto(self, details):
        details['source'] = self.name
        await self.emit('court.veto', details)

    async def emit_testimony(self, details):
        details['judge_name'] = self.name
        await self.emit('court.testimony', details)
