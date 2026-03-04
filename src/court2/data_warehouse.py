# src/court2/data_warehouse.py
import os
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
            cls._instance.event_store = {} # key: SYMBOL_TYPE -> list of CourtEvent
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

    def add_event(self, event):
        """أرشفة حدث هيكلي في المخزن الدائم"""
        from src.court2.event_types import CourtEvent
        if not isinstance(event, CourtEvent):
            logger.warning(f"⚠️ محاولة إضافة كائن غير معروف كحدث: {type(event)}")
            return

        key = f"{event.symbol}_{event.event_type.value}"
        if key not in self.event_store:
            self.event_store[key] = []
        
        # إضافة الحدث مع الحفاظ على الحجم الأقصى
        self.event_store[key].append(event)
        if len(self.event_store[key]) > 100:
            self.event_store[key] = self.event_store[key][-100:]
        
        logger.info(f"🏛️ [ARCHIVE] Event persisted in Warehouse: {event.event_type.value} @ {event.price:.2f}")

    def get_events(self, symbol: str, event_type: str, limit: int = 10) -> List:
        """جلب آخر الأحداث المؤرشفة لنوع معين"""
        key = f"{symbol}_{event_type}"
        return self.event_store.get(key, [])[-limit:]

    def types(self, symbol: str, timestamp: datetime = None) -> List[str]:
        """
        محاكاة منطق البحث عن أنواع الأحداث النشطة.
        تُستخدم من قبل القضاة للتحقق من توافر الأحداث اللازمة للإجماع.
        """
        all_event_types = []
        for key, store in self.event_store.items():
            if symbol in key:
                if timestamp:
                    # فلترة الأحداث التي حصلت في آخر ساعة قبل هذا الوقت لضمان الصلة
                    cutoff = timestamp - pd.Timedelta(hours=1)
                    active = [e for e in store if cutoff <= e.timestamp <= timestamp]
                    all_event_types.extend([e.event_type.value for e in active])
                else:
                    all_event_types.extend([e.event_type.value for e in store])
        
        return list(set(all_event_types))

    def save_snapshot(self, path: str = "data/live_snapshots"):
        """حفظ الـ buffers كاملة (مفتوحة + مغلقة) في ملفات Parquet."""
        os.makedirs(path, exist_ok=True)
        for key, buffer in self.buffers.items():
            if not buffer:
                continue
            try:
                df = pd.DataFrame(buffer)
                filepath = os.path.join(path, f"{key}.parquet")
                df.to_parquet(filepath, index=False)
            except Exception as e:
                logger.warning(f"⚠️ فشل حفظ {key}: {e}")

# Global Instance
warehouse = DataWarehouse()
