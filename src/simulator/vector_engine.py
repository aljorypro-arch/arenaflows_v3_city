import pandas as pd
import pandas_ta as ta
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger("ArenaFlows.Simulator.VectorEngine")

@dataclass
class ScanResult:
    timestamp: int
    action: str
    price: float
    reason: str
    confidence: float

class VectorEngine:
    """
    ⚡ آلة الزمن (The Time Machine)
    محرك فحص متجه (Vectorized Scanner) فائق السرعة.
    يقوم بحساب المؤشرات واكتشاف الإشارات لآلاف الشموع في أجزاء من الثانية.
    """
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        if self.df.empty:
            logger.warning("⚠️ VectorEngine initialized with empty DataFrame")

    def run_golden_beast_logic(self) -> List[Dict[str, Any]]:
        """
        تطبيق منطق GoldenBeast بشكل متجه (Vectorized).
        السرعة: ~5ms لسنة كاملة من البيانات.
        """
        df = self.df
        if len(df) < 200: return []

        # 1. حساب المؤشرات دفعة واحدة
        # EMA Cross
        df['ema_fast'] = df.ta.ema(length=9)
        df['ema_slow'] = df.ta.ema(length=21)
        
        # Volume Filter
        df['vol_sma'] = df.ta.sma(close=df['volume'], length=20)
        df['vol_high'] = df['volume'] > df['vol_sma']
        
        # Trend Filter
        df['ema_200'] = df.ta.ema(length=200)
        df['trend_up'] = df['close'] > df['ema_200']
        df['trend_down'] = df['close'] < df['ema_200']

        # 2. كشف التقاطعات (Crossovers) باستخدام المنطق المتجه
        # Golden Cross: Fast > Slow AND Fast_prev <= Slow_prev
        df['golden_cross'] = (df['ema_fast'] > df['ema_slow']) & (df['ema_fast'].shift(1) <= df['ema_slow'].shift(1))
        
        # Death Cross: Fast < Slow AND Fast_prev >= Slow_prev
        df['death_cross'] = (df['ema_fast'] < df['ema_slow']) & (df['ema_fast'].shift(1) >= df['ema_slow'].shift(1))

        # 3. استخراج الإشارات
        signals = []
        
        # فلترة الإشارات الصحيحة فقط (Sniper Mode)
        # Buy Signals
        buy_mask = df['golden_cross'] & df['trend_up'] & df['vol_high']
        buy_indices = df.index[buy_mask]

        for idx in buy_indices:
            row = df.loc[idx]
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "BUY",
                "price": row['close'],
                "basis": "Golden Beast V2 (Vectorized): Strong Trend + Vol Breakout",
                "strategy": "GoldenBeastV2"
            })

        # Sell Signals
        sell_mask = df['death_cross'] & df['trend_down'] & df['vol_high']
        sell_indices = df.index[sell_mask]
        
        for idx in sell_indices:
            row = df.loc[idx]
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "SELL",
                "price": row['close'],
                "basis": "Golden Beast V2 (Vectorized): Bear Trend + Vol Breakout",
                "strategy": "GoldenBeastV2"
            })

        logger.info(f"🚀 Time Machine Scan Complete: Found {len(signals)} signals in {len(df)} candles.")
        return sorted(signals, key=lambda x: x['timestamp'])

    def run_sovereign_titan_optimized_logic(self) -> List[Dict[str, Any]]:
        """
        ⚡ Sovereign Titan OPTIMIZED (Vectorized)
        Genetic Parameters: Fast=16, Slow=33, Trend=171, RSI<59, RSI>29
        """
        df = self.df
        if len(df) < 200: return []

        # 1. Genome Parameters (Hardcoded from Forge result)
        fast_len = 16
        slow_len = 33
        trend_len = 171
        rsi_buy_max = 59
        rsi_sell_min = 29
        vol_len = 20

        # 2. Indicators
        df['ema_fast'] = df.ta.ema(length=fast_len)
        df['ema_slow'] = df.ta.ema(length=slow_len)
        df['trend_gate'] = df.ta.ema(length=trend_len)
        df['rsi'] = df.ta.rsi(length=14)
        df['vol_sma'] = df.ta.sma(close=df['volume'], length=vol_len)

        # 3. Logic
        # Crosses
        df['golden_cross'] = (df['ema_fast'] > df['ema_slow']) & (df['ema_fast'].shift(1) <= df['ema_slow'].shift(1))
        df['death_cross'] = (df['ema_fast'] < df['ema_slow']) & (df['ema_fast'].shift(1) >= df['ema_slow'].shift(1))
        
        # Filters
        df['is_liquid'] = df['volume'] > df['vol_sma']
        df['is_uptrend'] = df['close'] > df['trend_gate']
        df['is_downtrend'] = df['close'] < df['trend_gate']
        df['rsi_safe_buy'] = df['rsi'] < rsi_buy_max
        df['rsi_safe_sell'] = df['rsi'] > rsi_sell_min

        # 4. Signals
        signals = []
        
        # BUY
        buy_mask = df['golden_cross'] & df['is_uptrend'] & df['is_liquid'] & df['rsi_safe_buy']
        for idx in df.index[buy_mask]:
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "BUY",
                "price": df.loc[idx, 'close'],
                "basis": "Titan Optimized: Genetic Fit Entry",
                "strategy": "SovereignTitan_OPTIMIZED"
            })
            
        # SELL
        sell_mask = df['death_cross'] & df['is_downtrend'] & df['is_liquid'] & df['rsi_safe_sell']
        for idx in df.index[sell_mask]:
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "SELL",
                "price": df.loc[idx, 'close'],
                "basis": "Titan Optimized: Genetic Fit Entry",
                "strategy": "SovereignTitan_OPTIMIZED"
            })
            
        return sorted(signals, key=lambda x: x['timestamp'])

    def run_strategy(self, strategy_name: str) -> List[Dict[str, Any]]:
        """واجهة عامة لتشغيل الاستراتيجيات المتجهة."""
        name = strategy_name.lower().replace("_", "").replace(" ", "")
        
        if name in ["goldenbeast", "goldenbeastv2"]:
            return self.run_golden_beast_logic()
            
        if "titan" in name:
            return self.run_sovereign_titan_optimized_logic()
        
        return []
