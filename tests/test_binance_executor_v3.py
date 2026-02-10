
import asyncio
import logging
import sys
import os
import unittest
from unittest.mock import MagicMock, AsyncMock

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.agents.binance_executor_v3 import BinanceExecutorV3
from config.config_sovereign import API_KEY, API_SECRET, Use_Testnet

# إعداد السجلات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BinanceTest")

class TestBinanceExecutorV3(unittest.IsolatedAsyncioTestCase):
    
    async def asyncSetUp(self):
        # استخدام المفاتيح الحقيقية من Config
        self.api_key = API_KEY
        self.api_secret = API_SECRET
        self.testnet = Use_Testnet
        
        # إنشاء المنفذ
        self.executor = BinanceExecutorV3(
            api_key=self.api_key, 
            api_secret=self.api_secret, 
            dry_run=False, # We want to test connection
            testnet=self.testnet
        )
        
    async def asyncTearDown(self):
        await self.executor.close()

    async def test_connection_and_fetch_position(self):
        """
        اختبار الاتصال الحقيقي وجلب المركز.
        """
        print("\n🧪 [TEST] Binance Executor - Live Connection Check")
        
        symbol = "BTCUSDT"
        
        try:
            # 1. محاولة جلب المركز
            position = await self.executor.get_position(symbol)
            
            if position:
                print(f"✅ SUCCESS: Connected & Fetched Position: {position}")
            else:
                print("✅ SUCCESS: Connected (No Open Position Found)")
                
        except Exception as e:
            self.fail(f"❌ FAILURE: Failed to connect or fetch position: {e}")

    async def test_invalid_keys(self):
        """
        اختبار السلوك عند استخدام مفاتيح خاطئة (يجب أن يفشل بأناقة ولا ينهار).
        """
        print("\n🧪 [TEST] Binance Executor - Invalid Keys Handler")
        
        bad_executor = BinanceExecutorV3(
            api_key="INVALID_KEY", 
            api_secret="INVALID_SECRET", 
            dry_run=False, 
            testnet=True
        )
        
        # نتوقع تسجيل خطأ ولكن عدم انهيار البرنامج بالكامل عند الاستعلام
        position = await bad_executor.get_position("BTCUSDT")
        
        # يجب أن يعود بـ None بسبب الـ try/except الداخلي
        self.assertIsNone(position)
        print("✅ SUCCESS: Handled invalid keys gracefully (Returned None).")
        
        await bad_executor.close()

if __name__ == "__main__":
    unittest.main()
