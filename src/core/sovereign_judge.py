import pandas as pd
import numpy as np
import logging
from typing import Any, Dict, List, Optional
from src.core.agent import BaseAgent

class BaseSovereignJudge(BaseAgent):
    """
    🏗️ القالب السيادي الموحد للقضاة (Sovereign Vector Framework) - النسخة المحسنة v2.1
    """
    
    def __init__(self, name, bus):
        super().__init__(name, bus)
        self.vector_data = None 
        self.use_precomputed = False

    def pre_compute_indicators(self, df: pd.DataFrame):
        """
        🚀 مكننة التجهيز: تحويل البيانات لنمط Vectorized وتخزينها للبحث السريع.
        """
        self.logger.info(f"🧬 Framework: Vectorizing indicators for {self.name}...")
        
        try:
            work_df = df.copy()
            # توحيد التوقيت لضمان مطابقة البحث لاحقاً
            if 'timestamp' in work_df.columns:
                work_df['timestamp'] = pd.to_datetime(work_df['timestamp'])
                work_df.set_index('timestamp', inplace=True)
            elif not isinstance(work_df.index, pd.DatetimeIndex):
                work_df.index = pd.to_datetime(work_df.index)
            
            # 1. حساب المؤشرات القياسية (نستخدم adjust=False لسرعة الـ Warp)
            work_df['ema_20'] = work_df['close'].ewm(span=20, adjust=False).mean()
            work_df['ema_50'] = work_df['close'].ewm(span=50, adjust=False).mean()
            
            # 2. استدعاء المؤشرات المخصصة
            self.compute_custom_indicators(work_df)
            
            # 3. تخزين النواة المتجهة
            self.vector_data = work_df
            self.use_precomputed = True
            
            self.logger.info(f"✅ Framework: {len(self.vector_data)} records vectorized for {self.name}.")
        except Exception as e:
            self.logger.error(f"❌ Framework Error in pre_compute: {e}")
            self.use_precomputed = False

    def compute_custom_indicators(self, df: pd.DataFrame):
        pass

    def get_current_indicators(self, symbol: str) -> dict:
        """
        🔄 جلب المؤشرات مع معالجة ذكية لأنواع التوقيت.
        """
        df = self.get_df()
        if df is None or df.empty:
            return {}

        current_row = df.iloc[-1]
        
        # الحصول على التوقيت الحالي وتوحيده
        raw_ts = current_row.get('timestamp')
        if raw_ts is None:
            raw_ts = current_row.name
        
        ts = pd.to_datetime(raw_ts)

        if self.use_precomputed and self.vector_data is not None:
            try:
                # البحث في المصفوفة المحسوبة مسبقاً
                res = self.vector_data.loc[ts].to_dict()
                # نضمن وجود التوقيت في القاموس للتوافق مع المنطق القضائي
                res['timestamp'] = ts
                return res
            except KeyError:
                # إذا فشل البحث الزمني، نلجأ للحساب المباشر (أبطأ ولكن آمن)
                return self.calculate_live_indicators(df)
        else:
            return self.calculate_live_indicators(df)

    def calculate_live_indicators(self, df: pd.DataFrame) -> dict:
        current_row = df.iloc[-1]
        # حساب EMA سريع للـ Live
        ema_20 = df['close'].ewm(span=20).mean().iloc[-1]
        ema_50 = df['close'].ewm(span=50).mean().iloc[-1]
        
        return {
            "ema_20": ema_20,
            "ema_50": ema_50,
            "close": current_row['close'],
            "open": current_row['open'],
            "high": current_row['high'],
            "low": current_row['low'],
            "timestamp": pd.to_datetime(current_row.get('timestamp', current_row.name))
        }
