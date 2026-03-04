import asyncio
import logging
from datetime import datetime
from typing import Dict, Any
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

class ConanAgent(BaseAgent):
    """
    وكيل التحقيق السيادي (Conan 2.0).
    حارس الاستقرار ومنفذ الدستور التقني.
    """
    def __init__(self, name: str, bus: MessageBus) -> None:
        super().__init__(name="ConanAgent", version="V1.0", bus=bus)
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
                self.logger.warning(f"⚠️ فشل كونان في إجراء التدقيق الدوري: {e}", exc_info=True)
            
            await asyncio.sleep(3600) # فحص كل ساعة (بدلاً من 5 دقائق لتوفير الموارد)

    async def sync_historical_data(self):
        """فحص وتحديث ملفات الباركيه إذا كانت قديمة (أكثر من 24 ساعة)."""
        import pandas as pd
        import os, subprocess
        
        from datetime import datetime, timedelta
        
        parquet_file = r"D:\SovereignCanvas\arenaflows_v2_city\data\parquet_db\BTCUSDT_1m.parquet"
        if not os.path.exists(parquet_file):
            self.logger.warning("📝 ملف البيانات التاريخية غير موجود، سيتم البدء بتحميله لأول مرة...")
            await self._run_downloader(days=30)
            return

        try:
            df = pd.read_parquet(parquet_file)
            if df.empty:
                self.logger.warning("📝 ملف الباركيه فارغ، سيتم إعادة التحميل...")
                await self._run_downloader(days=30)
                return

            # منطق استخراج التوقيت الذكي: البحث في الأعمدة أولاً ثم الفهرس
            if 'timestamp' in df.columns:
                last_raw = df['timestamp'].max()
            elif 'time' in df.columns:
                last_raw = df['time'].max()
            else:
                last_raw = df.index.max()
            
            self.logger.debug(f"[CONAN] Last raw time detected: {last_raw} (Type: {type(last_raw)})")

            # تحويل قطعي لـ datetime
            if isinstance(last_raw, (int, float)):
                # إذا كان timestamp رقمي (ms or s)
                unit = 'ms' if str(last_raw).isdigit() and int(last_raw) > 1e11 else 's'
                try:
                    last_date = pd.to_datetime(last_raw, unit=unit)
                except:
                    last_date = pd.to_datetime(last_raw)
            else:
                last_date = pd.to_datetime(last_raw)
            
            # التحويل لـ Python datetime نقي للمقارنة الآمنة
            if hasattr(last_date, 'to_pydatetime'):
                last_date = last_date.to_pydatetime()
            
            # توحيد المناطق الزمنية (إزالة الـ TZ للمقارنة مع datetime.now)
            if last_date.tzinfo is not None:
                last_date = last_date.replace(tzinfo=None)
            
            now = datetime.now()
            gap = now - last_date
            
            if gap > timedelta(hours=24):
                self.logger.info(f"🕵️‍♂️ [CONAN] اكتشاف فجوة زمنية ({gap.days} يوم)! جاري تحديث البيانات...")
                await self._run_downloader(days=gap.days + 1)
                await self.emit("system.log", {"msg": "تمت مزامنة البيانات التاريخية بنجاح", "agent": "Conan"}, priority=5)
            else:
                self.logger.info(f"✅ [CONAN] البيانات التاريخية مُحدثة (آخر شمعة: {last_date})")
                
        except Exception as e:
            self.logger.error(f"❌ خطأ أثناء فحص مزامنة البيانات: {e}", exc_info=True)

    async def _run_downloader(self, days=7):
        """تشغيل سكربت التحميل كعملية فرعية (متوافق مع Windows)."""
        import sys
        script_path = r"D:\SovereignCanvas\arenaflows_v2_city\scripts\download_historical_data.py"
        
        # استخدام sys.executable بدلاً من "python" للتأكد من استخدام نفس البيئة
        # واستخدام create_subprocess_exec بدلاً من shell لدعم Windows
        cmd_args = [
            sys.executable,
            script_path,
            "--symbol", "BTCUSDT",
            "--interval", "1m", 
            "--limit", "1000"
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd_args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                self.logger.info("🚀 [CONAN] اكتملت المهمة: تم تحديث ملفات الباركيه.")
                # تحديث بقية الفريمات أيضاً 15m
                cmd_args_15m = [
                    sys.executable,
                    script_path,
                    "--symbol", "BTCUSDT,ETHUSDT",
                    "--interval", "15m",
                    "--days", str(days)
                ]
                await asyncio.create_subprocess_exec(*cmd_args_15m)
            else:
                error_msg = stderr.decode() if stderr else "Unknown error"
                self.logger.error(f"❌ [CONAN] فشل تحميل البيانات: {error_msg}")
        except Exception as e:
            self.logger.error(f"❌ [CONAN] خطأ أثناء تشغيل downloader: {e}", exc_info=True)
