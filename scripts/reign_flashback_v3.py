"""
🕰️ الوميض المرتد - الإصدار الثالث (Flashback V3)
محاكاة النظام الحالي على البيانات التاريخية (Jan 28)
"""
import asyncio
import logging
import sys
import os
from datetime import datetime, timedelta

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.bus_v2_multisymbol import MultiSymbolMessageBus as MessageBus
from src.agents.SovereignReplay_V3 import SovereignReplay_V3 as SovereignReplay
from src.core.scheduler import SovereignScheduler
from src.court.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.agents.wave_judge import WaveJudge
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court.judge_loader import JudgeLoader
import json
from tqdm import tqdm

# ==============================================================================
# 👁️ VISUAL REAPER (Data Aggregator)
# ==============================================================================
class VisualReaper:
    """يجمع البيانات أثناء المحاكاة لإنتاج التقرير البصري السيادي."""
    def __init__(self, symbol="BTCUSDT"):
        self.symbol = symbol
        self.klines = []
        self.trades = []
        self.judgments = []
        self.swings = []
        self.waves = []
        
    def add_kline(self, kline):
        self.klines.append(kline)
        
    def add_trade(self, trade):
        self.trades.append(trade)
        
    def add_judgment(self, judgment):
        self.judgments.append(judgment)
        
    def export(self, filename="oracle_data.json"):
        # التأكد من وجود المجلدات
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        data = {
            "symbol": self.symbol,
            "klines": self.klines,
            "trades": self.trades,
            "judgments": self.judgments,
            "swings": self.swings,
            "waves": self.waves
        }
        
        # 1. حفظ ملف JSON
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            
        # 2. توليد ملف HTML (Oracle Dashboard)
        template_path = "src/web/oracle_dashboard_template.html"
        if os.path.exists(template_path):
            with open(template_path, "r", encoding="utf-8") as f:
                template = f.read()
            
            # حقن البيانات بشكل أنظف
            import json as j
            import re
            json_str = j.dumps(data, ensure_ascii=False)
            
            # استخدام Regex لاستبدال كتلة data بالكامل
            pattern = r"const data = \{.*?\};"
            final_html = re.sub(pattern, f"const data = {json_str};", template, flags=re.DOTALL)
            
            html_filename = filename.replace(".json", ".html")
            with open(html_filename, "w", encoding="utf-8") as f:
                f.write(final_html)
            return html_filename
            
        return filename


# ==============================================================================
# 🏛️ PROCLAMATION LOGGING SYSTEM
# ==============================================================================
PROCLAMATION_LEVEL = 25
logging.addLevelName(PROCLAMATION_LEVEL, "PROCLAMATION")

def _console(self, message, *args, **kwargs):
    if self.isEnabledFor(PROCLAMATION_LEVEL):
        self._log(PROCLAMATION_LEVEL, message, args, **kwargs)

logging.Logger.console = _console
log_format = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"

# تهيئة كائن التوثيق السيادي (Global Logger)
logger = logging.getLogger("FlashbackV3")

async def main():
    # ضيف هنا حذف المسار D:\SovereignCanvas\arenaflows_v2_city\logs\flashback_v3.log
    if os.path.exists("logs/flashback_v3.log"):
        # إغلاق أي معالجات قديمة إن وجدت (للاحتياط)
        logging.shutdown()
        try:
            os.remove("logs/flashback_v3.log")
        except PermissionError:
            # إذا فشل الحذف في ويندوز، نكتفي بفتحه بوضع الكتابة 'w' لاحقاً لتصفيره
            pass

    # الآن نضع إعدادات التسجيل بعد التنظيف
    file_handler = logging.FileHandler("logs/flashback_v3.log", mode='w', encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter(log_format))

    console_handler = logging.StreamHandler()
    console_handler.setLevel(PROCLAMATION_LEVEL)
    console_handler.setFormatter(logging.Formatter(log_format))

    # إعادة ضبط الإعدادات الأساسية
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    # الصمت السيادي: القضاة والنظام يكتبون للملف فقط، الكونسول مخصص للبروجرس بر
    logging.basicConfig(level=logging.INFO, handlers=[file_handler])
    
    # السماح فقط بالرسائل المهمة جداً بالظهور في الكونسول يدوياً
    logger.addHandler(console_handler)
    logger.info("⏳ ================(V3 Engines) Starting...================")
    logger.console("⏳ Sovereign Flashback Protocol (V3 Engines) Starting...")
    
    # 🏹 السرعة المتفق عليها (3x - 10x)
    TIME_WARP_SPEED = 1000
    
    # 1. المكونات الأساسية
    bus = MessageBus()
    scheduler = SovereignScheduler(interval_minutes=1)
    # ⚠️ FLASHBACK: ملفات منفصلة عن Live (تم التصحيح)
    karma = KarmaLedger(storage_path="data/karma_ledger_flashback.json")
    reaper = VisualReaper(symbol="BTCUSDT")

    
    # 2. تحميل القضاة
    strategies_path = os.path.join(os.path.dirname(__file__), "..", "src", "strategies")
    judges = JudgeLoader.load_judges_from_folder(strategies_path, bus)
    
    # القضاة المستهدفون للاختبار
    target_judges = ["Judge_Sovereign_MathV4"]
    judges = [j for j in judges if j.name in target_judges]
    
    logger.console(f"⚔️ Spec Ops Team for History Warp: {[j.name for j in judges]}")
    
    # قاضي الموجات في الخلفية
    wave_oracle = WaveJudge("WaveOracle", bus)
    
    # 3. المنظومة التنفيذية (المحاكي فقط)
    simulator = SovereignExchange("Simulator", bus, initial_balance=10000.0)
    
    # 4. تدشين المحاكي وتصفير الخزينة قبل طي الزمان
    await simulator.reset(initial_usdt=3000.0)
    # بوابة السيادة في وضع DEMO دائماً أثناء الوميض
    gate = SovereignGate(bus, executor_live=None, executor_sim=simulator, mode="DEMO", leverage=5.0)
    
    # ⚠️ FLASHBACK: قاعدة بيانات منفصلة
    recorder = JudicialRecorderDB(db_path="data/court_flashback/flashback_v3.db")
    council = CouncilSession(judges, gate, karma, bus=bus, recorder=recorder)
    
    # 4. مدير المراكز (Position Manager)
    from src.court.position_manager import PositionManager
    position_manager = PositionManager(karma)

    # 5. بروتوكول السفر عبر الزمن (The Time Lord)
    # ملاحظة: الملف موجود في data/parquet_db/BTCUSDT_1m.parquet
    replay = SovereignReplay("Chronos", bus, symbol="BTCUSDT", timeframe="5m") # نستخدم 5د كمرجع للمجلس
    
    # 6. ربط المجلس بالجدول الزمني (الاصطناعي - مزامنة تامة)
    last_session_time = None
    session_count = 0
    pbar = None

    async def on_ohlcv_simulation_trigger(event):
        nonlocal last_session_time, session_count, pbar
        p = event.payload
        if p['symbol'] != "BTCUSDT": return
        
        if pbar: pbar.update(1)
        
        current_sim_time = datetime.fromisoformat(p['timestamp'])
        
        # 👁️ Reaper: سجل الشمعة
        reaper.add_kline({
            "timestamp": p['timestamp'],
            "open": p['open'],
            "high": p['high'],
            "low": p['low'],
            "close": p['close'],
            "volume": p['volume']
        })

        # عقد الجلسة كل 5 دقائق من وقت المحاكاة (أو كل دقيقة لمراقبة أدق)
        interval = 5 
        if last_session_time is None or current_sim_time >= last_session_time + timedelta(minutes=interval):
            # 🕒 مزامنة السعر اللحظية لضمان الدقة المطلقة
            current_price = float(p['close'])
            simulator.current_prices["BTCUSDT"] = current_price
            prices = {"BTCUSDT": current_price}
            
            # تحديث وقت الجلسة فوراً لمنع التكرار في نظام السرعة العالية
            last_session_time = current_sim_time
            session_count += 1
            
            # وعي المراكز
            virtual_pos = position_manager.get_virtual_position("BTCUSDT", current_price)
            
            # تشغيل المجلس
            await council.convene(prices, position=virtual_pos)
            # مراجعة الكارما
            await karma.audit_pending_votes(prices)
            
            # 👁️ Reaper: سجل قرارات المجلس (طبقة الشفافية)
            judge_weights = {}
            for j in judges:
                judge_weights[j.name] = await karma.get_judge_weight(j.name)

            # استخراج تفاصيل الأصوات الفردية
            member_votes = []
            for v in council.last_votes:
                member_votes.append({
                    "judge": v.judge_name,
                    "direction": v.direction,
                    "confidence": v.confidence,
                    "comment": v.comment
                })

            reaper.add_judgment({
                "timestamp": current_sim_time.isoformat(),
                "price": current_price,
                "judgment": council.last_judgment,
                "weights": judge_weights,
                "votes": member_votes # إضافة طبقة الشفافية هنا
            })

    # 🏹 Reaper: مراقبة الصفقات من المحاكي عبر الأحداث
    async def on_trade_reap(event):
        p = event.payload
        if p.get('status') == 'FILLED':
            reaper.add_trade({
                "timestamp": datetime.now().isoformat(),
                "sim_time": last_session_time.isoformat() if last_session_time else p.get('timestamp'),
                "type": p['side'],
                "price": p['price'],
                "amount": p['amount'],
                "pnl": p.get('pnl', 0)
            })
    bus.subscribe("trade.order_status", on_trade_reap)

    # الاشتراك في الحدث الذي يبثه الـ Replay
    bus.subscribe("market.ohlcv", on_ohlcv_simulation_trigger)

    # 7. التشغيل
    print("🏗️  Bootstrapping Time Engines (Sim-Synced Mode)...")
    # تم إزالة await .setup() لأن run() تقوم باستدعائه داخلياً في BaseAgent لمنع تكرار الاشتراكات
    
    tasks = [
        asyncio.create_task(bus.start()),
        asyncio.create_task(replay.run()),
        asyncio.create_task(simulator.run()),
        asyncio.create_task(wave_oracle.run())
        # تم إلغاء المجدول الحقيقي
    ]
    
    for judge in judges:
        tasks.append(asyncio.create_task(judge.run()))

    logger.console("🚀 Warp Ready. Initiating Time Leap to Jan 28, 2026...")
    
    # ضبط تاريخ البداية لـ 10 أيام (من 24 يناير)
    start_date = datetime(2026, 1, 24, 15, 42, 0)
    
    # تصفير المحاكي لضمان بداية نظيفة (Reset Balance & Positions)
    await simulator.reset(initial_usdt=3000.0)
    
    # تصفير سجل الكارما لمحاكاة نقية (Reset Ghost Positions)
    karma.pending_votes = []
    karma._save()
    
    # بدء طي الزمان بالسرعة المطلوبة (10x)
    await asyncio.sleep(2) 
    
    # تجهيز مؤشر التقدم البصري
    total_candles = 3000 # نفس قيمة max_candles في start_warp
    pbar = tqdm(total=total_candles, desc="⚔️  Warping Through Time", unit="candle", bar_format='{l_bar}{bar:40}{r_bar}{bar:-10b}')
    
    await replay.start_warp(speed=TIME_WARP_SPEED, start_date=start_date, max_candles=total_candles)

    if pbar: pbar.close()
    
    logger.console(f"🏁 Flashback Complete. Executed {session_count} Council Sessions. The Truth has been revealed.")
    
    # 🌊 استخراج أرجوحات SwingMACD (طبقة بصرية إضافية)
    try:
        from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
        import pandas as pd
        
        # تحويل الشموع المجموعة إلى DataFrame
        df_klines = pd.DataFrame(reaper.klines)
        if not df_klines.empty:
            indicator = SwingMACD_v10()
            results = indicator.calculate(df_klines)
            
            # استخراج النقاط التي تمثل أرجوحات فقط
            reaper.swings = [
                {
                    "timestamp": r["timestamp"],
                    "price": r["price_at_swing"],
                    "type": r["swing_type"],
                    "color": r["color"]
                }
                for r in results if r.get("swing_type") is not None
            ]
            logger.console(f"📈 Detected {len(reaper.swings)} Swings for Visual Layer.")
    except Exception as e:
        logger.error(f"⚠️ Failed to extract swings: {e}")

    # 👁️ تصدير التقرير
    json_path = reaper.export(f"docs/REPORTS/data_flashback_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    logger.console(f"📊 Visual Data Sealed at: {json_path}")
    
    await bus.stop()
    for t in tasks: t.cancel()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 تم قطع السفر عبر الزمن.")
