import json
import os
from datetime import datetime
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class JudicialRecorder(BaseAgent):
    """
    مسجل المحكمة المطور (Judicial Recorder V2).
    يقوم بتنظيم "القضايا" بدلاً من تسلسل الأحداث المبعثرة.
    """
    def __init__(self, name: str, bus: MessageBus, log_dir: str = "data/court"):
        super().__init__(name, bus)
        self.log_dir = log_dir
        self.log_path = os.path.join(log_dir, f"court_legacy_{datetime.now().strftime('%Y%m%d')}.json")
        self.cases = {}
        self.current_sim_time = "UNKNOWN"
        self.batch_counter = 0
        self.BATCH_SIZE = 100  # حفظ كل 100 قضية

    async def setup(self):
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
            
        self.weights_log_path = os.path.join(self.log_dir, f"weights_timeline_{datetime.now().strftime('%Y%m%d')}.json")
        self.weights_history = []
            
        self.logger.info(f"📜 مسجل المحكمة مستعد في المسار السيادي: {self.log_path}")
        self.logger.info(f"📊 مسجل الأوزان مستعد: {self.weights_log_path}")
        
        self.subscribe("chronos.set_sim_time", self.on_time_sync)
        # نكتفي بمراقبة المندوبات (Mandates) لأنها تحتوي على السجل الكامل للقضية
        self.subscribe("court.mandate", self.on_mandate)
        # مراقبة بث الأوزان
        self.subscribe("weights.broadcast", self.on_weights_broadcast)

    async def on_time_sync(self, event: ArenaEvent):
        self.current_sim_time = event.payload.get("full_date", "UNKNOWN")

    async def on_mandate(self, event: ArenaEvent):
        """استلام سجل قضية كامل ومؤرشف."""
        payload = event.payload
        case_id = payload.get("case_id")
        
        self.cases[case_id] = {
            "case_id": case_id,
            "timestamp": payload.get("timestamp"),
            "symbol": payload.get("symbol"),
            "hunter": payload.get("hunter"),
            "motive": payload.get("motive"),
            "status": payload.get("status"),
            "metadata": {
                "simulated_time": self.current_sim_time,
                "recorded_at": datetime.now().isoformat()
            },
            "verdict": payload.get("verdict"),
            "testimonies": payload.get("testimonies", [])
        }
        
        # زيادة العداد وحفظ الدفعة إذا اكتملت
        self.batch_counter += 1
        if self.batch_counter >= self.BATCH_SIZE:
            self._save_archive()
            self.batch_counter = 0

    async def on_weights_broadcast(self, event: ArenaEvent):
        """تخزين لقطة للأوزان الحالية."""
        self.weights_history.append(event.payload)
        # حفظ الأوزان بشكل أسرع (كل 10 تحديثات) لضمان الاستجابة في التايم لاين
        if len(self.weights_history) % 10 == 0:
            self._save_weights_archive()

    def _save_weights_archive(self):
        """حفظ سجل الأوزان."""
        try:
            with open(self.weights_log_path, "w", encoding="utf-8") as f:
                json.dump({"history": self.weights_history}, f, indent=4, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"❌ فشل أرشفة الأوزان: {e}")

    def _save_archive(self):
        """حفظ سجل القضايا بصيغة منظمة."""
        try:
            def datetime_handler(obj):
                if isinstance(obj, datetime):
                    return obj.isoformat()
                raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
            
            with open(self.log_path, "w", encoding="utf-8") as f:
                json.dump({"cases": list(self.cases.values())}, f, indent=4, ensure_ascii=False, default=datetime_handler)
        except Exception as e:
            self.logger.error(f"❌ فشل أرشفة القضية: {e}")

    def finalize(self):
        # حفظ ما تبقى في الذاكرة
        self._save_archive()
        self._save_weights_archive()
        self.logger.info(f"✅ تم تأمين الأرشيف القضائي في {self.log_path}")
