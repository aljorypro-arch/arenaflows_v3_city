import pandas as pd
import os
from datetime import timedelta

def find_market_phases(symbol):
    path = f'data/parquet_db/{symbol}_1m.parquet'
    df = pd.read_parquet(path)
    # Resample to 4h to see clear trends
    df_4h = df.resample('4h').agg({'open':'first', 'high':'max', 'low':'min', 'close':'last'})
    df_4h['pct_change'] = df_4h['close'].pct_change()
    
    # Simple trend identification
    # Uptrend: 3 consecutive 4h candles with positive change or > 5% move in 24h
    # Downtrend: 3 consecutive 4h candles with negative change or > 5% drop in 24h
    # Sideways: Low volatility in 48h
    
    print(f"\n=== {symbol} Phase Identification ===")
    
    # Let's find a big move for uptrend (window=6 x 4h = 24h)
    uptrend = df_4h['close'].rolling(window=6).apply(lambda x: (x[5]/x[0] - 1) > 0.05, raw=True)
    uptrend_dates = df_4h[uptrend == 1].index
    if not uptrend_dates.empty:
        start = uptrend_dates[0] - timedelta(days=2) # 2 days overlap
        end = uptrend_dates[0] + timedelta(days=2)
        print(f"UPTREND Candidate: {start.strftime('%Y-%m-%d %H:%M')} to {end.strftime('%Y-%m-%d %H:%M')}")
        
    # Downtrend
    downtrend = df_4h['close'].rolling(window=6).apply(lambda x: (x[5]/x[0] - 1) < -0.05, raw=True)
    downtrend_dates = df_4h[downtrend == 1].index
    if not downtrend_dates.empty:
        start = downtrend_dates[0] - timedelta(days=2) # 2 days overlap
        end = downtrend_dates[0] + timedelta(days=2)
        print(f"DOWNTREND Candidate: {start.strftime('%Y-%m-%d %H:%M')} to {end.strftime('%Y-%m-%d %H:%M')}")
        
    # Sideways (Low volatility index)
    vol = df_4h['close'].rolling(window=12).std() / df_4h['close'].rolling(window=12).mean()
    sideways_dates = df_4h[vol < vol.quantile(0.1)].index
    if not sideways_dates.empty:
        start = sideways_dates[0] - timedelta(days=2) # 2 days overlap
        end = sideways_dates[0] + timedelta(days=2)
        print(f"SIDEWAYS Candidate: {start.strftime('%Y-%m-%d %H:%M')} to {end.strftime('%Y-%m-%d %H:%M')}")

find_market_phases('BTCUSDT')
find_market_phases('ETHUSDT')
