
import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignHunterZen(BaseAgent):
    """
    Sovereign Zen (Simplicity):
    Trigger: Heiken Ashi Color Flip.
    No other filters.
    Includes Data Starvation Fix.
    """
    async def setup(self):
        self.vars = {
            "last_ha_color": None,
        }
        self.required_timeframes = ['15m']
        self.logger.info(f'[SovereignHunterZen] Mode: Zen (HA Flip Only)')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        # MANUAL SYNC FIX
        await self.on_market_ohlcv_sync(event)
        
        df = self.get_df()
        if len(df) < 5: return

        # HA Calculation
        df_ha = df.copy()
        df_ha['ha_close'] = (df_ha['open'] + df_ha['high'] + df_ha['low'] + df_ha['close']) / 4
        df_ha['ha_open'] = (df_ha['open'].shift(1) + df_ha['close'].shift(1)) / 2 
        
        current_ha_close = df_ha['ha_close'].iloc[-1]
        current_ha_open = df_ha['ha_open'].iloc[-1]
        current_color = 'GREEN' if current_ha_close > current_ha_open else 'RED'
        
        if self.vars["last_ha_color"] is None:
             self.vars["last_ha_color"] = current_color
             return

        if self.vars["last_ha_color"] != current_color:
            self.vars["last_ha_color"] = current_color
            confidence = 0.85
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
