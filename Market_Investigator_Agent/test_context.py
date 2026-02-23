import os
import json
from context_collector import ContextCollector

def test_collector():
    collector = ContextCollector()
    event_data = {
        "type": "TEST_TRIGGER",
        "direction": "UP",
        "change_percent": 1.5,
        "start_price": 50000,
        "current_price": 50750,
        "detected_at": "2026-02-23T04:30:00Z"
    }

    print("🧪 Starting Manual Context Collection Test...")
    try:
        folder_path = collector.collect(event_data)
        
        # التحقق من وجود الملفات
        price_file = os.path.join(folder_path, "price.json")
        context_file = os.path.join(folder_path, "context.json")
        
        if os.path.exists(price_file) and os.path.exists(context_file):
            print(f"✅ Success! Files created in: {folder_path}")
            
            with open(context_file, "r") as f:
                data = json.load(f)
                print(f"📌 Market Price Captured: {data['market_context'].get('current_price')}")
                print(f"📌 Funding Rate Captured: {data['funding_data'].get('lastFundingRate')}")
        else:
            print("❌ Failed! Files were not created properly.")
            
    except Exception as e:
        print(f"❌ Error during test: {e}")

if __name__ == "__main__":
    test_collector()
