import sys
import os
import unittest
import json
from fastapi.testclient import TestClient

# إضافة مسار المشروع لجعل الاستيراد ممكناً
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.core.web_server import app, STATIC_PATH

# محاكاة تشغيل السيرفر لربط الملفات الثابتة في بيئة الاختبار
import os
if os.path.exists(STATIC_PATH):
    from fastapi.staticfiles import StaticFiles
    try:
        app.mount("/", StaticFiles(directory=STATIC_PATH, html=True), name="static")
    except:
        pass

client = TestClient(app)

class TestSovereignServer(unittest.TestCase):
    """
    🧪 اختبارات نقاط النهاية السيادية (Endpoints Testing).
    تضمن أن القلب الرقمي (FastAPI) يستجيب بشكل سليم.
    """

    def test_01_health_pulse(self):
        """فحص نبض الصحة."""
        response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "sovereign_alive")
        print("✅ تم التحقق من نبض السيرفر.")

    def test_02_forge_audit_security(self):
        """اختبار الرقابة الجنائية في المصنع."""
        # 1. كود سليم
        safe_code = "class MyAgent(BaseAgent): pass"
        response = client.post("/forge/audit", json={"code": safe_code})
        self.assertTrue(response.json()["safe"])
        
        # 2. كود محظور (Rule Violation)
        unsafe_code = "import os; os.remove('system.py')"
        response = client.post("/forge/audit", json={"code": unsafe_code})
        self.assertFalse(response.json()["safe"])
        self.assertIn("محاولة وصول محظورة", response.json()["reason"])
        print("✅ تم التحقق من أمن المصنع (Forge Audit).")

    def test_03_weight_api_structure(self):
        """التحقق من هيكلة بيانات الميزان والنبض."""
        response = client.get("/api/weightandmizen")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("cases", data)
        self.assertIn("weights", data)
        print("✅ تم التحقق من هيكلية بيانات الميزان.")

    def test_04_forge_chat_mock(self):
        """اختبار الدردشة في المصنع (بدون الحاجة لـ Ollama حقيقي)."""
        response = client.post("/forge/chat", json={"prompt": "Hello"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("reply", response.json())
        print("✅ تم التحقق من مسار الدردشة (Forge Chat).")

    def test_05_static_files_access(self):
        """التحقق من وصول السيرفر لملفات الواجهة والمصنع."""
        # 1. التحقق من الساحة الرئيسية
        resp_index = client.get("/")
        self.assertEqual(resp_index.status_code, 200)
        self.assertIn("ArenaFlows", resp_index.text)
        
        # 2. التحقق من المصنع
        resp_forge = client.get("/forge.html")
        self.assertEqual(resp_forge.status_code, 200)
        self.assertIn("The Forge", resp_forge.text)
        print("✅ تم التحقق من استدامة روابط الساحة والمصنع (Static Files).")

if __name__ == "__main__":
    print("\n" + "⚖️" * 20)
    print("🚀 بدء اختبارات السيرفر السيادي")
    print("⚖️" * 20 + "\n")
    unittest.main()
