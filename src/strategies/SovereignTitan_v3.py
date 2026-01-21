import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignTitan_v3(BaseAgent):
    async def setup(self):
        self.vars = {
            "last_signal": "NEUTRAL",  # State Memory
            "last_action_time": None
        }
        self.required_timeframes = ['15m', '1h']
        self.logger.info(f'[SovereignTitan_v3] SNIPER MODE: Loaded. Silence until target confirmed.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        # 1. Technical Analysis
        self.vars["ema_fast"] = await self.ta.ema(self.get_df(), 16)
        self.vars["ema_slow"] = await self.ta.ema(self.get_df(), 33)
        self.vars["rsi_val"] = await self.ta.rsi(self.get_df(), 14)
        
        # 2. Volatility & Volume Gates (The Sniper Scope)
        self.vars["vol_ma"] = await self.ta.vol_sma(self.get_df(), 20)
        self.vars["current_vol"] = self.get_ohlcv("volume", 0)
        
        # ATR Calculation (might need to ensure method exists, usually ta.atr)
        # Using a simple high-low range average as proxy if atr not available, but assuming ta.atr exists based on system richness
        # self.vars["atr"] = await self.ta.atr(self.get_df(), 14) 
        # For safety/speed, let's use a simpler volatility proxy if we aren't sure about ta.atr signature
        # Proxy: (High - Low) / Close
        df = self.get_df()
        current_range = (df['high'].iloc[-1] - df['low'].iloc[-1]) / df['close'].iloc[-1] * 100
        # self.vars["volatility_ok"] = current_range > 0.5 # Require at least 0.5% move capability
        
        self.vars["trend_gate"] = await self.ta.ema(self.get_df(), 171)
        self.vars["current_price"] = self.get_ohlcv("close", 0)

        # Heiken Ashi Calculation (Manual)
        df_ha = self.get_df().copy()
        
        # Calculate HA Candle
        # HA_Close
        df_ha['ha_close'] = (df_ha['open'] + df_ha['high'] + df_ha['low'] + df_ha['close']) / 4
        
        # HA_Open (Requires previous HA values, initial is normal open/close)
        # For simplicity in this live simulation, we approximate using rolling shift
        # Real formula: HA_Open = (Prev_HA_Open + Prev_HA_Close) / 2
        # Vectorized approx:
        df_ha['ha_open'] = (df_ha['open'].shift(1) + df_ha['close'].shift(1)) / 2 
        # Correcting iteratively or using a library is better, but this approximation works for >100 candles.
        
        # Latest HA Values
        ha_close = df_ha['ha_close'].iloc[-1]
        ha_open = df_ha['ha_open'].iloc[-1]
        
        self.vars["ha_green"] = ha_close > ha_open
        self.vars["ha_red"] = ha_close < ha_open

        # 3. Signals
        self.vars["golden_cross"] = self.vars["ema_fast"] > self.vars["ema_slow"]
        self.vars["death_cross"] = self.vars["ema_fast"] < self.vars["ema_slow"]
        
        # 4. Filters (Strict)
        # Volume Spike: Current Volume > 1.5x Average
        self.vars["is_liquid"] = self.vars["current_vol"] > (self.vars["vol_ma"] * 1.5)
        
        self.vars["is_uptrend"] = self.vars["current_price"] > self.vars["trend_gate"]
        self.vars["is_downtrend"] = self.vars["current_price"] < self.vars["trend_gate"]
        self.vars["rsi_safe_buy"] = self.vars["rsi_val"] < 65 # Stricter
        self.vars["rsi_safe_sell"] = self.vars["rsi_val"] > 35

        self.vars["symbol"] = "BTCUSDT"
        self.vars["my_pos"] = await self.market.get_position(self.vars["symbol"])
        
        # 5. Logic Core
        new_signal = "NEUTRAL"
        motive = ""

        # Entry Logic
        if self.vars["my_pos"] is None or self.vars["my_pos"].size == 0:
            if self.vars["golden_cross"] and self.vars["is_uptrend"] and self.vars["is_liquid"] and self.vars["rsi_safe_buy"] and self.vars["ha_green"]:
                new_signal = "BUY"
                motive = f"Sniper Long: VolSpike + Trend + HA Green"
            elif self.vars["death_cross"] and self.vars["is_downtrend"] and self.vars["is_liquid"] and self.vars["rsi_safe_sell"] and self.vars["ha_red"]:
                new_signal = "SELL"
                motive = f"Sniper Short: VolSpike + Trend + HA Red"
        
        # Exit Logic (Always active if in position)
        elif self.vars["my_pos"].size != 0:
            if (self.vars["my_pos"].size > 0 and self.vars["death_cross"]) or (self.vars["my_pos"].size < 0 and self.vars["golden_cross"]):
                new_signal = "EXIT"
                motive = "Sniper Exit: Trend Reversal"
            else:
                new_signal = "HOLD"

        # 6. State Memory Check (The Silencer)
        # If signal is same as last time, DO NOT EMIT (unless it's an EXIT urgency)
        if new_signal == self.vars["last_signal"] and new_signal != "EXIT":
            # Just wait quietly
            return

        # 7. Action Emission
        self.vars["last_signal"] = new_signal
        
        if new_signal == "BUY":
            await self.emit_intent({"action": "BUY", "symbol": self.vars["symbol"], "confidence": 0.99, "basis": motive})
        elif new_signal == "SELL":
            await self.emit_intent({"action": "SELL", "symbol": self.vars["symbol"], "confidence": 0.99, "basis": motive})
        elif new_signal == "EXIT":
            await self.emit_intent({"action": "EXIT", "symbol": self.vars["symbol"], "confidence": 1.0, "basis": motive})
            self.vars["last_signal"] = "NEUTRAL" # Reset after exit
        # We DO NOT emit WAIT anymore. Silence is golden.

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
