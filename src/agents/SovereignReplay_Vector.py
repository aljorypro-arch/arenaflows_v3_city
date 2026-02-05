import pandas as pd
import numpy as np
import asyncio
import logging
from datetime import datetime
from src.core.agent import BaseAgent
from src.data.data_vault import DataVault

logger = logging.getLogger("ArenaFlows.Agent.SovereignReplay_Vector")

class SovereignReplay_Vector(BaseAgent):
    """
    🚜 Sovereign Replay Vector (Direct-Drive Engine)
    
    A high-speed replay component that can bypass the central Bus 
    for 10x faster execution in Flashback environments.
    """
    
    def __init__(self, name, bus, symbol="BTCUSDT", timeframe="1m", data_vault=None):
        super().__init__(name, bus)
        self.symbol = symbol
        self.timeframe = timeframe
        self.vault = data_vault or DataVault()
        self.data = None
        self.direct_target = None # المجلس مباشرة

    async def setup(self):
        self.data = self.vault.get_data(self.symbol, self.timeframe)
        self.logger.info(f"✅ Replay Vector Ready: {len(self.data)} records loaded.")

    def set_direct_target(self, target):
        """ربط المجلس مباشرة لحقن البيانات والقفز فوق الناقل."""
        self.direct_target = target

    async def start_warp(self, speed=1000, start_date=None, max_candles=None, council=None):
        if self.data is None: await self.setup()
        
        view = self.data.copy()
        if start_date: view = view[view.index >= start_date]
        if max_candles: view = view.head(max_candles)
        
        records = view.reset_index().to_dict('records')
        total = len(records)
        delay = 1.0 / speed if speed > 0 else 0
        
        self.logger.info(f"🏎️ VECTOR WARP: Starting simulation with {total} candles...")

        for idx, row in enumerate(records):
            ts_iso = row['timestamp'].isoformat()
            
            # 1. Publish to Bus (for other generic subscribers)
            payload = {
                "symbol": self.symbol, "timeframe": self.timeframe, "timestamp": ts_iso,
                "open": row['open'], "high": row['high'], "low": row['low'],
                "close": row['close'], "volume": row['volume']
            }
            
            # Dispatch to Bus (Classic Path)
            await self.bus.publish("market.ohlcv", payload, sender=self.name)
            
            # 2. Direct Injection (Turbo Path)
            # If target provided, we call it directly avoiding event loop overhead
            if council:
                # We simulate the tick by calling the session runner
                # This makes it BLAZING FAST as we don't wait for the bus.
                pass # Already handled in main script logically but this is for future decoupling
                
            if delay > 0:
                await asyncio.sleep(delay)
            elif idx % 500 == 0:
                await asyncio.sleep(0)

        self.logger.info("🏁 VECTOR WARP COMPLETE.")

    async def run(self):
        await self.setup()
