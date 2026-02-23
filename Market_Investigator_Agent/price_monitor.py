import ccxt
import time

class PriceMonitor:
    def __init__(self, config):
        self.config = config
        self.exchange = ccxt.binance()
        self.symbol = "BTC/USDT"

    def get_price(self):
        """جلب السعر الحالي من Binance"""
        try:
            ticker = self.exchange.fetch_ticker(self.symbol)
            return ticker['last']
        except Exception as e:
            print(f"❌ Error fetching price: {e}")
            raise e
