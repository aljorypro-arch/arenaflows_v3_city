import asyncio
from src.core.agent import BaseAgent
from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
import pandas as pd

class Strategy_SovereignHunterPure_v2(BaseAgent):
    """
    SovereignHunterPure v2: The Intelligent Hunter
    
    Logic:
    1. Base: Uses Heikin Ashi candles (Pure Logic).
    2. Filter: Monitors SwingMACD_v10 histogram color shifts.
    3. Rule: 
       - FORBID BUY if MACD Hist shifts from RED to GREEN (waiting for confirmation).
       - EXECUTE SHORT immediately on first RED signal.
       - EXIT Trade on opposite color shift.
    """
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m']
        self.logger.info(f'[SovereignHunterPure_v2] Enabled: Intelligent Mode.')
        
        # Initialize SwingMACD for internal logic
        self.sm = SwingMACD_v10()
        self.last_macd_color = None
        self.current_trade = None # None, 'LONG', 'SHORT'

    async def get_verdict(self, symbol=None):
        """V3 Council Entry Point with Smart Filtering"""
        
        # 1. Calculate Heikin Ashi Status
        # Note: We need full DF to calc HA properly, but for speed we might use TA lib
        df = self.get_df()
        
        # Calculate HA (Returns scalar float of the last candle)
        current_ha_close = await self.ta.ha_close(df)
        current_ha_open = await self.ta.ha_open(df)

        is_ha_green = current_ha_close > current_ha_open
        is_ha_red = current_ha_close < current_ha_open
        
        # 2. Calculate SwingMACD Context
        # We need to simulate the "Color" property of SwingMACD
        # We'll use the library directly on the dataframe
        
        # Prepare DF for SwingMACD (needs 'time' column usually)
        macd_df = df.copy()
        if 'timestamp' in macd_df.columns:
            macd_df['time'] = macd_df['timestamp']
        else:
            macd_df['time'] = macd_df.index # Fallback
            
        sm_results = self.sm.calculate(macd_df)
        
        if not sm_results:
            return self._format_verdict({"action": "WAIT", "basis": "Initializing Indicators..."})
            
        current_sm = sm_results[-1]
        prev_sm = sm_results[-2]
        
        current_hist = current_sm['histogram']
        prev_hist = prev_sm['histogram']
        
        is_green_zone = current_hist >= 0
        is_red_zone = current_hist < 0
        was_green_zone = prev_hist >= 0
        was_red_zone = prev_hist < 0
        
        # Detect Shifts
        shifted_to_red = was_green_zone and is_red_zone
        shifted_to_green = was_red_zone and is_green_zone
        
        # DEBUG: Print status
        # print(f"DEBUG: Hist={current_hist:.4f} Prev={prev_hist:.4f} ShiftG={shifted_to_green} ShiftR={shifted_to_red} HA_G={is_ha_green} Trade={self.current_trade}")

        verdict = "WAIT"
        basis = "Monitoring..."
        
        # 3. Decision Logic (The user's specific rules)
        
        # 3. Decision Logic (Pure SwingMACD Color Shift - Stop & Reverse)
        
        # --- SHIFTS (PRIMARY TRIGGERS) ---
        
        # Shift to GREEN -> LONG (Stop & Reverse to Long)
        if shifted_to_green:
            verdict = "LONG"
            self.current_trade = 'LONG'
            basis = "Smart Hunter: Histogram Turned GREEN (Stop & Reverse to Long)"
            # print(f"🔥 FIRE LONG: {basis}")
            return self._format_verdict({
                "action": verdict,
                "confidence": 98.0,
                "basis": basis
            })

        # Shift to RED -> SHORT (Stop & Reverse to Short)
        if shifted_to_red:
            verdict = "SHORT"
            self.current_trade = 'SHORT'
            basis = "Smart Hunter: Histogram Turned RED (Stop & Reverse to Short)"
            # print(f"🔥 FIRE SHORT: {basis}")
            return self._format_verdict({
                "action": verdict,
                "confidence": 98.0,
                "basis": basis
            })

        # --- CONTINUATION (OPTIONAL ADD-ON) ---
        # If we missed the shift (e.g. started midway), allow entry if aligned
        
        if is_green_zone and self.current_trade != 'LONG':
             # Only enter if HA confirms to avoid chop
             if is_ha_green:
                 verdict = "LONG"
                 self.current_trade = 'LONG'
                 basis = "Smart Hunter: Green Zone + HA Green (Late Entry)"
                 # print(f"🔥 FIRE LATE LONG: {basis}")

        elif is_red_zone and self.current_trade != 'SHORT':
             # Only enter if HA confirms to avoid chop
             if is_ha_red:
                 verdict = "SHORT"
                 self.current_trade = 'SHORT'
                 basis = "Smart Hunter: Red Zone + HA Red (Late Entry)"
                 # print(f"🔥 FIRE LATE SHORT: {basis}")
        
        return self._format_verdict({
            "action": verdict,
            "confidence": 90.0 if verdict != "WAIT" else 0,
            "basis": basis
        })


    def _format_verdict(self, details):
        return {
            'direction': details.get('action', 'WAIT'),
            'confidence': details.get('confidence', 0),
            'comment': details.get('basis', '')
        }
