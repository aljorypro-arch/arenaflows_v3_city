import os
import json
import requests
import ccxt
from datetime import datetime

class ContextCollector:
    def __init__(self, base_dir="events"):
        self.base_dir = base_dir
        self.exchange = ccxt.binance()

    def create_event_folder(self, timestamp):
        """إنشاء مجلد زمني للحدث"""
        dt = datetime.fromtimestamp(timestamp)
        folder_name = dt.strftime("%Y-%m-%d_%H-%M")
        path = os.path.join(self.base_dir, folder_name)
        os.makedirs(path, exist_ok=True)
        return path

    def fetch_funding_rates(self, symbol="BTCUSDT"):
        """جلب معدلات التمويل الحالية (مؤشر مهم للسيولة)"""
        try:
            # Binance Public API for Funding Rate
            url = f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={symbol}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return {
                    "lastFundingRate": data.get("lastFundingRate"),
                    "nextFundingTime": data.get("nextFundingTime"),
                    "markPrice": data.get("markPrice")
                }
        except Exception as e:
            return {"error": str(e)}

    def fetch_market_sentiment(self):
        """جلب مؤشرات السوق العامة"""
        try:
            ticker = self.exchange.fetch_ticker('BTC/USDT')
            return {
                "current_price": ticker['last'],
                "volume_24h": ticker['quoteVolume'],
                "change_24h": ticker['percentage']
            }
        except Exception as e:
            return {"error": str(e)}

    def fetch_news_headlines(self):
        """جلب عناوين أخبار عاجلة (مصدر افتراضي للمرحلة الثانية)"""
        try:
            return {
                "source": "CryptoNews_Stream",
                "captured_at": datetime.utcnow().isoformat(),
                "status": "Monitoring Active"
            }
        except Exception as e:
            return {"error": str(e)}

    def collect(self, event_data):
        """الوظيفة الرئيسية: تجميع كل شيء وحفظه"""
        timestamp = datetime.utcnow().timestamp()
        folder_path = self.create_event_folder(timestamp)

        context = {
            "trigger_event": event_data,
            "market_context": self.fetch_market_sentiment(),
            "funding_data": self.fetch_funding_rates(),
            "news_snapshot": self.fetch_news_headlines(),
            "collection_time": datetime.utcnow().isoformat()
        }

        # حفظ الحدث الرئيسي
        with open(os.path.join(folder_path, "price.json"), "w") as f:
            json.dump(event_data, f, indent=2)

        # حفظ السياق
        with open(os.path.join(folder_path, "context.json"), "w") as f:
            json.dump(context, f, indent=2)

        print(f"💾 Evidence Saved to: {folder_path}")
        return folder_path
