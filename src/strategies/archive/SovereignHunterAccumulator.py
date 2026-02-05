
import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignHunterAccumulator(BaseAgent):
    """
    Sovereign Accumulator (Deep Thinking):
    Logic: Buffer signals for 2 mins. Fire ONLY if multiple signals confirm.
    Includes Data Starvation Fix.
    """
    def __init__(self, name, bus):
        super().__init__(name, bus)
        self.required_timeframes = ['1m', '5m']

    async def setup(self):
        self.vars = {
            "last_ha_color": None,
            "signal_buffer": [],
        }
        self.logger.info(f'[SovereignHunterAccumulator] Mode: Deep Thinking')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        # MANUAL SYNC FIX
        await self.on_market_ohlcv_sync(event)

        df = self.get_df()
        if len(df) < 35: return

        # HA Calculation
        df_ha = df.copy()
        df_ha['ha_close'] = (df_ha['open'] + df_ha['high'] + df_ha['low'] + df_ha['close']) / 4
        df_ha['ha_open'] = (df_ha['open'].shift(1) + df_ha['close'].shift(1)) / 2 
        
        current_ha_close = df_ha['ha_close'].iloc[-1]
        current_ha_open = df_ha['ha_open'].iloc[-1]
        current_color = 'GREEN' if current_ha_close > current_ha_open else 'RED'
        
        # AI Proxy Analysis
        decision, confidence = self.simulate_ai_pa_analysis(df.tail(30), current_color)
        
        if confidence > 65:
            now = self.ohlcv_data.get('timestamp', ['NOW'])[0]
            signal = {"timestamp": now, "direction": decision, "confidence": confidence}
            self.vars["signal_buffer"].append(signal)
            
            if len(self.vars["signal_buffer"]) > 5:
                self.vars["signal_buffer"].pop(0)
            
            buffer = self.vars["signal_buffer"]
            # Relaxed Logic: 2 consecutive signals instead of 3 for testing
            if len(buffer) >= 2:
                last_2 = buffer[-2:]
                directions = [s['direction'] for s in last_2]
                confidences = [s['confidence'] for s in last_2]
                
                if all(d == decision for d in directions):
                    # Check avg confidence > 70
                    if sum(confidences)/len(confidences) >= 70:
                        motive = f"Accumulator: 2x Confirmed | Avg Conf {sum(confidences)/len(confidences):.1f}"
                        await self.emit_intent({
                            "action": decision, 
                            "symbol": "BTCUSDT", 
                            "confidence": confidences[-1]/100, 
                            "basis": motive
                        })
                        self.vars["signal_buffer"] = [] 

    def simulate_ai_pa_analysis(self, df_window, ha_color):
        start = df_window.iloc[0]['close']
        end = df_window.iloc[-1]['close']
        change_pct = (end - start) / start * 100
        body_sizes = (df_window['close'] - df_window['open']).abs()
        avg_body = body_sizes.mean()
        last_body = body_sizes.iloc[-1]
        is_strong_candle = last_body > (avg_body * 1.0)
        
        confidence = 60
        decision = "WAIT"
        
        if ha_color == 'GREEN':
            decision = "BUY"
            if change_pct > 0.2: confidence += 10
            if is_strong_candle: confidence += 10
            if df_window.iloc[-1]['close'] > df_window['high'].max() * 0.99: confidence += 5
        elif ha_color == 'RED':
            decision = "SELL"
            if change_pct < -0.2: confidence += 10
            if is_strong_candle: confidence += 10
            if df_window.iloc[-1]['close'] < df_window['low'].min() * 1.01: confidence += 5
            
        return decision, min(99, confidence)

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
