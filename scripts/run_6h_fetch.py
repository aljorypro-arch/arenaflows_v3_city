import sys
import os
sys.path.append(os.getcwd())
from scripts.fetch_flashback_data import fetch_binance_data
fetch_binance_data(symbol='BTCUSDT', interval='15m', start_str='2026-02-28 14:17:00')
