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

    async def start_warp(self, speed=1000, start_date=None, max_candles=None, on_candle_sync=None):
        """
        🚀 محرك الوميض المسرع (Optimized Warp Drive - Stage 2)
        
        Args:
            speed: سرعة الضخ (0 لآقصى سرعة)
            start_date: تاريخ البدء
            max_candles: عدد الشموع الأقصى
            on_candle_sync: دالة الـ Callback للمزامنة الصفرية (Direct Injection)
        """
        if self.data is None: await self.setup()
        
        view = self.data.copy()
        if start_date: view = view[view.index >= start_date]
        if max_candles: view = view.head(max_candles)
        
        total = len(view)
        if total == 0:
            self.logger.error("❌ No candles to replay!")
            return

        # Phase 1 Optimization: Use NumPy arrays
        timestamps = view.index.values
        opens = view['open'].values
        highs = view['high'].values
        lows = view['low'].values
        closes = view['close'].values
        volumes = view['volume'].values

        delay = 1.0 / speed if speed > 0 else 0
        self.logger.info(f"🏎️ VECTOR WARP: Starting simulation with {total} candles (Optimized Stage 2 - Sovereign Pipeline)...")

        for i in range(total):
            # Efficiently convert timestamp to ISO format
            ts_iso = pd.Timestamp(timestamps[i]).isoformat()
            
            # Prepare payload
            payload = {
                "symbol": self.symbol, "timeframe": self.timeframe, "timestamp": ts_iso,
                "open": float(opens[i]), "high": float(highs[i]), "low": float(lows[i]),
                "close": float(closes[i]), "volume": float(volumes[i])
            }
            
            # 1. Direct Injection (Sovereign Pipeline)
            if on_candle_sync:
                # نمرر البيانات مباشرة للدالة المتزامنة (المجلس)
                await on_candle_sync(payload)
            else:
                # Dispatch to Bus (Classic Path - fallback)
                await self.bus.publish("market.ohlcv", payload, sender=self.name)
            
            # 2. Performance Throttle
            if delay > 0:
                await asyncio.sleep(delay)
            elif i % 500 == 0:
                await asyncio.sleep(0) # Yield for other tasks every 500 candles

        self.logger.info("🏁 VECTOR WARP COMPLETE.")

    async def run(self):
        await self.setup()
