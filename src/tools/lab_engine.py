from typing import Dict, List, Any
import pandas as pd
import pandas_ta as ta
import logging
from src.simulator.vector_engine import VectorEngine

logger = logging.getLogger("ArenaFlows.Lab.Engine")

class LabEngine(VectorEngine):
    """
    🧪 Lab Engine
    A specialized VectorEngine for the Laboratory.
    It overrides strategy logic to accept DYNAMIC PARAMETERS for optimization/backtesting.
    Does NOT affect the core Production Engine.
    """
    
    def run_dynamic_golden_beast(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parameterized version of GoldenBeast logic.
        Accepts genes (parameters) to drive the indicators.
        """
        df = self.df.copy()
        if len(df) < 200: return []

        # Extract Genes or use defaults
        fast_len = int(params.get("ema_fast", 9))
        slow_len = int(params.get("ema_slow", 21))
        trend_len = int(params.get("trend_ema", 200))
        vol_len = int(params.get("vol_sma", 20))
        
        # 1. Indicators
        df['ema_fast'] = df.ta.ema(length=fast_len)
        df['ema_slow'] = df.ta.ema(length=slow_len)
        df['vol_sma'] = df.ta.sma(close=df['volume'], length=vol_len)
        df['ema_trend'] = df.ta.ema(length=trend_len)
        
        # 2. Logic
        df['vol_high'] = df['volume'] > df['vol_sma']
        df['trend_up'] = df['close'] > df['ema_trend']
        df['trend_down'] = df['close'] < df['ema_trend']
        
        df['golden_cross'] = (df['ema_fast'] > df['ema_slow']) & (df['ema_fast'].shift(1) <= df['ema_slow'].shift(1))
        df['death_cross'] = (df['ema_fast'] < df['ema_slow']) & (df['ema_fast'].shift(1) >= df['ema_slow'].shift(1))

        # 3. Signal Extraction
        signals = []
        
        # BUY
        buy_mask = df['golden_cross'] & df['trend_up'] & df['vol_high']
        for idx in df.index[buy_mask]:
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "BUY",
                "price": df.loc[idx, 'close'],
                "type": "ENTRY_LONG"
            })
            
        # SELL
        sell_mask = df['death_cross'] & df['trend_down'] & df['vol_high']
        for idx in df.index[sell_mask]:
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "SELL",
                "price": df.loc[idx, 'close'],
                "type": "ENTRY_SHORT"
            })
            
        return sorted(signals, key=lambda x: x['timestamp'])

    def run_dynamic_sovereign_titan(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        ⚡ Sovereign Titan (Vectorized Lab Version)
        Logic:
           - EMA Crossover (Dynamic Fast/Slow)
           - Trend Filter (Price > EMA_Trend)
           - RSI Filter (Validation ranges)
           - Volume Filter (Vol > Vol_SMA_20)
        """
        df = self.df.copy()
        if len(df) < 200: return []

        # 1. Parse Genes
        fast_len = int(params.get("ema_fast", 9))
        slow_len = int(params.get("ema_slow", 21))
        trend_len = int(params.get("trend_gate", 50))
        rsi_buy_max = int(params.get("rsi_buy_max", 70))
        rsi_sell_min = int(params.get("rsi_sell_min", 30))
        
        # Hardcoded for now, can be gene later
        vol_len = 20 

        # 2. Indicators (Vectorized)
        df['ema_fast'] = df.ta.ema(length=fast_len)
        df['ema_slow'] = df.ta.ema(length=slow_len)
        df['trend_gate'] = df.ta.ema(length=trend_len)
        df['rsi'] = df.ta.rsi(length=14)
        df['vol_sma'] = df.ta.sma(close=df['volume'], length=vol_len)

        # 3. Logic Conditions
        # Crosses
        df['golden_cross'] = (df['ema_fast'] > df['ema_slow']) & (df['ema_fast'].shift(1) <= df['ema_slow'].shift(1))
        df['death_cross'] = (df['ema_fast'] < df['ema_slow']) & (df['ema_fast'].shift(1) >= df['ema_slow'].shift(1))
        
        # Filters
        df['is_liquid'] = df['volume'] > df['vol_sma']
        df['is_uptrend'] = df['close'] > df['trend_gate']
        df['is_downtrend'] = df['close'] < df['trend_gate']
        df['rsi_safe_buy'] = df['rsi'] < rsi_buy_max
        df['rsi_safe_sell'] = df['rsi'] > rsi_sell_min

        # 4. Signal Extraction
        signals = []
        
        # ENTRY BUY: Golden Cross + Uptrend + Liquid + RSI Safe
        buy_mask = df['golden_cross'] & df['is_uptrend'] & df['is_liquid'] & df['rsi_safe_buy']
        
        for idx in df.index[buy_mask]:
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "BUY",
                "price": df.loc[idx, 'close'],
                "type": "ENTRY_LONG"
            })
            
        # ENTRY SELL: Death Cross + Downtrend + Liquid + RSI Safe
        sell_mask = df['death_cross'] & df['is_downtrend'] & df['is_liquid'] & df['rsi_safe_sell']
        
        for idx in df.index[sell_mask]:
            ts = int(idx.timestamp() * 1000) if isinstance(idx, pd.Timestamp) else int(idx)
            signals.append({
                "timestamp": ts,
                "action": "SELL",
                "price": df.loc[idx, 'close'],
                "type": "ENTRY_SHORT"
            })
            
        return sorted(signals, key=lambda x: x['timestamp'])
