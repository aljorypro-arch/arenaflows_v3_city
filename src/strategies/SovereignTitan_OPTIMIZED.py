import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignTitan_OPTIMIZED(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m', '1h']
        self.logger.info(f'[SovereignTitan_OPTIMIZED] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        # MANUAL SYNC FIX
        await self.on_market_ohlcv_sync(event)
        
        if len(self.get_df()) < 35: return

        self.vars["ema_fast"] = await self.ta.ema(self.get_df(), 16)
        self.vars["ema_slow"] = await self.ta.ema(self.get_df(), 33)
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), 14)
        self.vars["vol_ma"] = await self.ta.vol_sma(self.get_df(), 20)
        self.vars["current_price"] = self.get_ohlcv("close", 0)
        self.vars["current_vol"] = self.get_ohlcv("volume", 0)
        self.vars["trend_gate"] = await self.ta.ema(self.get_df(), 171)
        self.vars["golden_cross"] = self.vars["ema_fast"] > self.vars["ema_slow"]
        self.vars["death_cross"] = self.vars["ema_fast"] < self.vars["ema_slow"]
        self.vars["is_liquid"] = self.vars["current_vol"] > self.vars["vol_ma"]
        self.vars["is_uptrend"] = self.vars["current_price"] > self.vars["trend_gate"]
        self.vars["is_downtrend"] = self.vars["current_price"] < self.vars["trend_gate"]
        self.vars["rsi_safe_buy"] = self.vars["rsi_val"] < 59
        self.vars["rsi_safe_sell"] = self.vars["rsi_val"] > 29
        # Heiken Ashi Calculation (Manual)
        df_ha = self.get_df().copy()
        df_ha['ha_close'] = (df_ha['open'] + df_ha['high'] + df_ha['low'] + df_ha['close']) / 4
        df_ha['ha_open'] = (df_ha['open'].shift(1) + df_ha['close'].shift(1)) / 2 
        
        ha_close = df_ha['ha_close'].iloc[-1]
        ha_open = df_ha['ha_open'].iloc[-1]
        
        self.vars["ha_green"] = ha_close > ha_open
        self.vars["ha_red"] = ha_close < ha_open

        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        if self.vars["my_pos"].size == 0:
            # Removed Golden/Death Cross requirement for speed
            if self.vars["rsi_safe_buy"] and self.vars["ha_green"]:
                await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "Titan Fast: HA Green + RSI Safe (No Cross Lag)"})
            elif self.vars["rsi_safe_sell"] and self.vars["ha_red"]:
                await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.95, "basis": "Titan Fast: HA Red + RSI Safe (No Cross Lag)"})
            else:
                await self.emit_intent({"action": "WAIT", "basis": "Titan: Awaiting HA Trend"})
        else:
            if (self.vars["my_pos"].size > 0 and self.vars["death_cross"]) or (self.vars["my_pos"].size < 0 and self.vars["golden_cross"]):
                await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": "Titan: Reverse Signal"})
            else:
                await self.emit_intent({"action": "HOLD", "basis": "Titan: Riding the Trend"})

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
        # يمكن استدعاؤها رداً على طلب أو استباقياً
        details['judge_name'] = self.name
        await self.emit('court.testimony', details)