# src/court2/data_warehouse.py
import pandas as pd
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger("ArenaFlows.Court.Warehouse")

class DataWarehouse:
    """
    مخزن البيانات المركزي (Data Warehouse)
    يقوم بتجميع شمعات السوق وتخزينها في بافر منظم لصالح القضاة والمجلس.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DataWarehouse, cls).__new__(cls)
            cls._instance.buffers = {} # key: SYMBOL_TIMEFRAME -> list of candle dicts
            cls._instance.max_size = 1000
        return cls._instance

    def update_candle(self, payload: dict):
        """تحديث البفر من رسالة Ohlcv"""
        symbol = payload.get("symbol")
        tf = payload.get("timeframe")
        if not symbol or not tf: return

        key = f"{symbol}_{tf}"
        if key not in self.buffers:
            self.buffers[key] = []

        candle = {
            "timestamp": pd.to_datetime(payload["timestamp"]),
            "open": float(payload["open"]),
            "high": float(payload["high"]),
            "low": float(payload["low"]),
            "close": float(payload["close"]),
            "volume": float(payload["volume"])
        }

        buffer = self.buffers[key]
        if buffer and buffer[-1]["timestamp"] == candle["timestamp"]:
            buffer[-1] = candle
        else:
            buffer.append(candle)

        if len(buffer) > self.max_size:
            self.buffers[key] = buffer[-self.max_size:]

    def get_df(self, symbol: str, timeframe: str) -> pd.DataFrame:
        """جلب البيانات كـ DataFrame"""
        key = f"{symbol}_{timeframe}"
        buffer = self.buffers.get(key, [])
        if not buffer:
             return pd.DataFrame()
        
        df = pd.DataFrame(buffer)
        df.set_index("timestamp", inplace=True)
        return df.sort_index()

# Global Instance
warehouse = DataWarehouse()
