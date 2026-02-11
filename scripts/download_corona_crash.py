import os
import pandas as pd
from datetime import datetime
from binance.client import Client
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CoronaDownloader")

def download_corona_data():
    client = Client()
    symbol = "BTCUSDT"
    interval = "5m"
    start_str = "8 Mar, 2020"
    end_str = "20 Mar, 2020"
    
    logger.info(f"🔽 Downloading {symbol} {interval} from {start_str} to {end_str}...")
    
    klines = client.get_historical_klines(symbol, interval, start_str, end_str)
    
    df = pd.DataFrame(klines, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_volume', 'trades', 'taker_buy_base',
        'taker_buy_quote', 'ignore'
    ])
    
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = df[col].astype(float)
        
    df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
    df.set_index('timestamp', inplace=True)
    
    output_path = "data/parquet_db/BTCUSDT_5m_corona.parquet"
    os.makedirs("data/parquet_db", exist_ok=True)
    df.to_parquet(output_path)
    
    logger.info(f"✅ Downloaded {len(df)} candles.")
    logger.info(f"💾 Saved to {output_path}")

if __name__ == "__main__":
    download_corona_data()
