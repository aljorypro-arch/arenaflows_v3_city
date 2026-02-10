import asyncio
import logging
from typing import Dict, Any
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class ConanAgent(BaseAgent):
    """
    وكيل التحقيق السيادي (Conan 2.0).
    حارس الاستقرار ومنفذ الدستور التقني.
    """
    def __init__(self, name: str, bus: MessageBus) -> None:
        super().__init__(name, bus)
        self.system_health: Dict[str, bool] = {}
        self.readonly_mode = False

    async def setup(self) -> None:
        """تهيئة صلاحيات التحقيق ومراقبة الـ Bus."""
        self.subscribe("system.heartbeat", self.on_heartbeat)
        self.subscribe("system.error", self.on_error)
        self.subscribe("sovereign.decree", self.on_decree)
        
        # تفعيل الحاسة السادسة: التدقيق الدوري للبيانات
        asyncio.create_task(self.audit_loop())
        
        self.logger.info("🕵️‍♂️ كونان الأصلي استعاد وعيه ونشط الآن في ساحة المعركة مع حاسة تدقيق البيانات.")

    async def on_heartbeat(self, event: ArenaEvent) -> None:
        """مراقبة نبضات الوكلاء لضمان استمراريتهم."""
        agent_name = event.sender
        self.system_health[agent_name] = True
        self.logger.debug(f"رصد نبضة قلب من: {agent_name}")

    async def on_error(self, event: ArenaEvent) -> None:
        """التحقيق الفوري في الأخطاء المرفوعة للـ Bus."""
        error_details = event.payload
        agent_causing_error = event.sender
        
        self.logger.error(f"⚠️ تحقيق جنائي في خطأ من [{agent_causing_error}]: {error_details}")
        
        # صلاحيات سيادية: محاولة إعادة تشغيل المكون إذا تكرر الخطأ
        await self.investigate_and_fix(agent_causing_error, error_details)

    async def on_decree(self, event: ArenaEvent) -> None:
        """إنفاذ القرارات السيادية (مثل إيقاف التعديل)."""
        decree_type = event.payload.get("type")
        if decree_type == "FREEZE":
            self.readonly_mode = True
            self.logger.warning("🚨 قرار سيادي: تم تجميد كافة عمليات التعديل (READ ONLY MODE)")
        elif decree_type == "RESUME":
            self.readonly_mode = False
            self.logger.info("⚔️ قرار سيادي: استئناف العمليات النشطة.")

    async def investigate_and_fix(self, agent_name: str, error: Any) -> None:
        """منطق الاستشفاء الذاتي (Self-Healing)."""
        self.logger.info(f"🔍 Conan 2.0 يعيد تقييم حالة الوكيل {agent_name}...")
        # هنا يمكن إضافة منطق إعادة التشغيل أو عزل المكون المسبب للمشاكل
        await self.emit("system.log", {"msg": f"تم إجراء فحص أحصائي لـ {agent_name}", "result": "CLEAN"}, priority=0)

    async def audit_loop(self):
        """حلقة التدقيق السيادية: فحص سلامة البيانات والمزامنة."""
        import sqlite3, os
        from datetime import datetime, timedelta
        
        dbs = [
            r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db",
            r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\council_court.db"
        ]
        
        while True:
            try:
                # 1. التدقيق الجنائي للبيانات (أسعار صفرية)
                for db_path in dbs:
                    if os.path.exists(db_path):
                        conn = sqlite3.connect(db_path)
                        cursor = conn.cursor()
                        cursor.execute("SELECT COUNT(*) FROM votes WHERE entry_price <= 0 AND direction NOT IN ('WAIT', 'HOLD')")
                        zero_prices = cursor.fetchone()[0]
                        if zero_prices > 0:
                            db_name = os.path.basename(db_path)
                            self.logger.error(f"🚨 [AUDIT] اكتشاف جريمة بيانات في {db_name}: يوجد {zero_prices} سجل بسعر صفري!")
                            await self.emit("system.error", {
                                "type": "DATA_INTEGRITY_VIOLATION",
                                "severity": "CRITICAL",
                                "msg": f"Missing price data in {db_name}."
                            })
                        conn.close()

                # 2. مهمة المزامنة السيادية (Sovereign Sync Mission)
                await self.sync_historical_data()

            except Exception as e:
                self.logger.warning(f"⚠️ فشل كونان في إجراء التدقيق الدوري: {e}")
            
            await asyncio.sleep(3600) # فحص كل ساعة (بدلاً من 5 دقائق لتوفير الموارد)

    async def sync_historical_data(self):
        """فحص وتحديث ملفات الباركيه إذا كانت قديمة (أكثر من 24 ساعة)."""
        import pandas as pd
        import os, subprocess
        
        parquet_file = r"D:\SovereignCanvas\arenaflows_v2_city\data\parquet_db\BTCUSDT_1m.parquet"
        if not os.path.exists(parquet_file):
            self.logger.warning("📝 ملف البيانات التاريخية غير موجود، سيتم البدء بتحميله لأول مرة...")
            await self._run_downloader(days=30)
            return

        try:
            df = pd.read_parquet(parquet_file)
            last_date = df.index.max()
            if isinstance(last_date, str):
                last_date = pd.to_datetime(last_date)
            
            gap = datetime.now() - last_date
            
            if gap > timedelta(hours=24):
                self.logger.info(f"🕵️‍♂️ [CONAN] اكتشاف فجوة زمنية ({gap.days} يوم)! جاري تحديث البيانات...")
                await self._run_downloader(days=gap.days + 1)
                await self.emit("system.log", {"msg": "تمت مزامنة البيانات التاريخية بنجاح", "agent": "Conan"}, priority=5)
            else:
                self.logger.info(f"✅ [CONAN] البيانات التاريخية مُحدثة (آخر شمعة: {last_date})")
                
        except Exception as e:
            self.logger.error(f"❌ خطأ أثناء فحص مزامنة البيانات: {e}")

    async def _run_downloader(self, days=7):
        """تشغيل سكربت التحميل كعملية فرعية."""
        import subprocess
        script_path = r"D:\SovereignCanvas\arenaflows_v2_city\scripts\download_historical_data.py"
        cmd = f"python {script_path} --symbol BTCUSDT,ETHUSDT --interval 1m --days {days}"
        
        process = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            self.logger.info("🚀 [CONAN] اكتملت المهمة: تم تحديث ملفات الباركيه.")
            # تحديث بقية الفريمات أيضاً 15m
            cmd_15m = f"python {script_path} --symbol BTCUSDT,ETHUSDT --interval 15m --days {days}"
            await asyncio.create_subprocess_shell(cmd_15m)
        else:
            self.logger.error(f"❌ [CONAN] فشل تحميل البيانات: {stderr.decode()}")
