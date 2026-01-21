import json
import os
from datetime import datetime, timezone, timedelta

class EconomicInterface:
    """
    الجسر الاقتصادي (Economic Interface).
    يوفر وصولاً سهلاً وقوياً لبيانات الأخبار لجميع الوكلاء.
    """
    def __init__(self, calendar_path: str = "data/economic_calendar.json"):
        self.calendar_path = calendar_path
        self.news_data = []
        self._load_calendar()

    def _load_calendar(self):
        try:
            if os.path.exists(self.calendar_path):
                with open(self.calendar_path, "r", encoding="utf-8") as f:
                    self.news_data = json.load(f)
        except:
            self.news_data = []

    async def is_high_impact_news_coming(self, minutes: int = 15) -> bool:
        """
        التحقق مما إذا كان هناك خبر عالي التأثير قادم خلال الدقائق المحددة.
        """
        # في النسخة الحالية، نعتمد على نافذة الـ 13:30 UTC كمثال للأخبار الكبرى
        # يمكن تطويرها لترتبط بـ API حقيقي للأخبار لاحقاً.
        now_utc = datetime.now(timezone.utc)
        news_time = now_utc.replace(hour=13, minute=30, second=0, microsecond=0)
        
        diff = (news_time - now_utc).total_seconds() / 60
        if 0 <= diff <= minutes:
            return True
        return False

    async def volatility_score(self) -> float:
        """
        إرجاع نتيجة تذبذب السوق المتوقعة (من 0.0 إلى 1.0).
        """
        if await self.is_high_impact_news_coming(30):
            return 0.95
        return 0.1 # هدوء افتراضي
