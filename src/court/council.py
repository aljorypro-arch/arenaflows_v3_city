import logging
import asyncio
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger("ArenaFlows.Court.Council")

@dataclass
class Verdict:
    direction: str  # BUY, SELL, HOLD, WAIT
    confidence: float  # 0.0 to 100.0
    comment: str
    judge_name: str
    # الحقول الجديدة من القاضي
    verdict_id: str = None  # Unique identifier (UUID)
    timestamp: str = None  # ISO timestamp من القاضي
    signature: str = None  # توقيع القاضي
    entry_price: float = None  # السعر المقترح من القاضي
    stop_loss: float = None  # Stop Loss
    take_profit: float = None  # Take Profit
    execution_time: float = 0.0  # زمن التفكير (ثانية)

class CouncilSession:
    """
    مجلس الحكمة (The Council of Wisdom).
    ينعقد دورياً لوزن آراء القضاة وإصدار المراسيم السيادية.
    """
    def __init__(self, judges: List[Any], execution_engine: Any, karma_ledger: Any, bus: Any = None, recorder: Any = None):
        self.judges = judges
        self.execution = execution_engine
        self.karma = karma_ledger
        self.bus = bus
        self.recorder = recorder
        self.last_judgment = "WAIT"
        self.last_votes: List[Verdict] = []
        self.last_mandate: Dict[str, Any] = None # ذاكرة المجلس لمنع تكرار نفس الأمر

    async def _consult_judge(self, judge: Any, position: Dict[str, Any]) -> Optional[Verdict]:
        """استجواب قاضٍ واحد مع حساب الزمن والحماية من التأخير."""
        start_time = datetime.now()
        try:
            # تغليف الاستدعاء بمهلة زمنية (Timeout Protection)
            # نمنح القاضي 2.0 ثانية كحد أقصى للتفكير
            verdict_data = await asyncio.wait_for(
                judge.get_verdict("BTCUSDT", my_pos=position),
                timeout=2.0
            )
            
            # حساب زمن التفكير
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            return Verdict(
                direction=verdict_data.get('direction', 'WAIT').upper(),
                confidence=float(verdict_data.get('confidence', 0.0)),
                comment=verdict_data.get('comment', ''),
                judge_name=judge.name,
                verdict_id=verdict_data.get('verdict_id'),
                timestamp=verdict_data.get('timestamp'),
                signature=verdict_data.get('signature'),
                entry_price=verdict_data.get('entry_price'),
                stop_loss=verdict_data.get('stop_loss'),
                take_profit=verdict_data.get('take_profit'),
                execution_time=duration
            )
        except asyncio.TimeoutError:
            logger.warning(f"⚠️ القاضي {judge.name} تجاوز المهلة المحددة (Timeout)!")
            return None
        except Exception as e:
            logger.error(f"⚠️ فشل القاضي {judge.name} في التصويت: {e}")
            return None

    async def convene(self, prices: Dict[str, float] = None, position: Dict[str, Any] = None):
        """
        🔨 عقد الجلسة (The Gavel Bangs).
        تستخدم التزامن (Concurrency) لجمع الأصوات بأقصى سرعة.
        """
        session_start = datetime.now()
        session_id = session_start.strftime("CASE-%Y%m%d-%H%M")
        
        if hasattr(logger, 'console'):
            logger.console(f"⚖️ Council Session Started (Case: {session_id})")
        else:
            logger.info(f"⚖️ Council Session Started (Case: {session_id})")
        
        # 1. إطلاق القضاة بشكل متوازي (Release the Kraken!)
        # نستخدم asyncio.gather لانتظار الجميع في آن واحد
        tasks = [self._consult_judge(judge, position) for judge in self.judges]
        results = await asyncio.gather(*tasks)
        
        # تصفية النتائج الصالحة فقط
        votes = [v for v in results if v is not None]
        
        # تسجيل مقاييس الأداء (Performance Metrics)
        if votes:
            fastest = min(votes, key=lambda x: x.execution_time)
            slowest = max(votes, key=lambda x: x.execution_time)
            total_time = (datetime.now() - session_start).total_seconds()
            
            perf_msg = (
                f"⏱️ Session Time: {total_time:.2f}s | "
                f"⚡ Fastest: {fastest.judge_name} ({fastest.execution_time:.2f}s) | "
                f"🐢 Slowest: {slowest.judge_name} ({slowest.execution_time:.2f}s)"
            )
            logger.info(perf_msg)
            
            for vote in votes:
                logger.info(f"🗳️ {vote.judge_name}: {vote.direction} (ثقة {vote.confidence}%) - {vote.execution_time:.2f}s")
        else:
            logger.warning("⚠️ No valid votes received this session!")

        # 🛡️ طبقة الشفافية: حفظ الأصوات الراهنة للاطلاع عليها
        self.last_votes = votes
        
        # 2. حساب الإجماع الموزون (تبقى كما هي)
        final_decision = await self._calculate_consensus(votes)
        self.last_judgment = final_decision['action']
        
        # تسجيل الأصوات في سجل الكارما للمحاسبة (بعد صدور القرار لضمان المزامنة)
        if self.karma:
            for vote in votes:
                # نمرر السعر المقترح من القاضي
                entry_price = vote.entry_price if vote.entry_price else 0.0
                
                # تريك سيادي: إذا كان قرار المجلس WAIT، نسجل الصوت بوضع "تجاهل" للمراقبة
                # لكي لا يظن القاضي نفسه في صفقة في الشمعة القادمة
                temp_vote = vote
                if final_decision['action'] == 'WAIT':
                    # إذا كان المجلس لم يوافق، فالصوت لا ينشئ مركراً مفتوحاً (PENDING)
                    # سنترك منطق audit_pending_votes يحاسبه لاحقاً كمستند
                    pass 
                
                await self.karma.record_vote(vote.judge_name, "BTCUSDT", vote, entry_price)

        # بث نتائج الجلسة للـ CLI
        if self.bus:
            session_info = {
                "session_id": session_id,
                "votes": [{"judge": v.judge_name, "dir": v.direction, "conf": v.confidence, "comment": v.comment, "time": v.execution_time} for v in votes],
                "result": final_decision
            }
            await self.bus.publish("court.session_report", session_info, "Council")

        # 3. التنفيذ بالاعتماد على الحافة (Edge-Triggered Execution)
        should_execute = False
        
        if final_decision['action'] in ['LONG', 'SHORT', 'EXIT', 'BUY', 'SELL']:
            # إذا لم يكن هناك مرسوم سابق، نفذ فوراً
            if self.last_mandate is None:
                should_execute = True
            else:
                # فحص التغير في الحالة (Edge Detection)
                action_changed = final_decision['action'] != self.last_mandate['action']
                size_changed = abs(final_decision['size'] - self.last_mandate['size']) > 1.0 # تغير أكثر من 1%
                
                if action_changed or size_changed:
                    should_execute = True
        
        if should_execute:
            self.last_mandate = final_decision
            msg = f"📜 SOVEREIGN DECREE: {final_decision['action']} | Size: {final_decision['size']}% | Score: {final_decision['score']:.1f}"
            if hasattr(logger, 'console'):
                logger.console(msg)
            else:
                logger.info(msg)
            if self.bus:
                await self.bus.publish("court.proclamation", {"message": f"🔥 DECREE: {final_decision['action']} issued with score {final_decision['score']:.1f}"}, "Council")
            
            if self.execution:
                await self.execution.execute_mandate(final_decision)
        elif final_decision['action'] in ['LONG', 'SHORT', 'EXIT', 'BUY', 'SELL']:
            logger.info(f"🛡️ EDGE FILTER: {final_decision['action']} quorum reached ({final_decision['score']:.1f}) but suppressed (Redundant Signal)")
        else:
            logger.info(f"🧘 Council Decision: WAIT (Quorum not reached - Score: {final_decision['score']:.1f})")

        # 4. الأرشفة
        if self.recorder:
            self.recorder.record_session(session_id, "BTCUSDT", final_decision, votes)

    async def _calculate_consensus(self, votes: List[Verdict]) -> Dict[str, Any]:
        """
        الجوهر الرياضي للعدالة.
        Score = Sum(Vote * Weight) / Sum(Weights)
        """
        total_score_buy = 0.0
        total_score_sell = 0.0
        total_score_exit = 0.0
        total_weight = 0.0
        if hasattr(logger, 'console'):
            logger.console(f'votes judge {len(votes)}')
        for vote in votes:
            # الحصول على وزن القاضي من سجل الكارما
            weight = 1.0
            if self.karma:
                weight = await self.karma.get_judge_weight(vote.judge_name)
            
            # القوة = الثقة * وزن القاضي
            power = vote.confidence * weight
            
            # Mapping Futures terms to Council terms (Sovereign Alignment)
            direction = vote.direction.upper()
            if direction in ['LONG', 'BUY']:
                total_score_buy += power
            elif direction in ['SHORT', 'SELL']:
                total_score_sell += power
            elif direction == 'EXIT':
                total_score_exit += power
                
            # نجمع الوزن فقط إذا كان القاضي قد شارك برأي (Buy/Sell/Wait)
            # لكن Wait لا تضيف لـ score_x ولكن تضيف للوزن الكلي (تخفف حدة القرار)
            total_weight += weight
            
        if total_weight == 0:
            return {'action': 'WAIT_there_is_hack', 'size': 0, 'score': 0, 'details': 'No valid votes'}

        # التطبيع (Normalization)
        avg_buy = total_score_buy / total_weight
        avg_sell = total_score_sell / total_weight
        avg_exit = total_score_exit / total_weight
        
        # المنطق السيادي لاختيار القرار
        action = 'WAIT'
        size = 0.0
        final_score = 0.0
        
        # 1. الأولوية للخروج (EXIT) إذا كان الإجماع قوياً
        if avg_exit >= 50.0:
            action = 'EXIT'
            final_score = avg_exit
            size = 100.0 # إغلاق كامل المركز دائماً
        
        # 2. إذا لم يكن هناك خروج، نفحص الدخول (Directional Bias)
        else:
            net_score = avg_buy - avg_sell 
            final_score = abs(net_score)
            
            if final_score >= 50.0:
                if net_score > 0:
                    action = 'LONG' # نستخدم المصطلحات السيادية
                else:
                    action = 'SHORT'
                
                size = final_score # نسبة مئوية تستخدم في بوابة الحجم
            
        return {
            'action': action,
            'size': size,
            'score': final_score,
            'details': f"L: {avg_buy:.1f}, S: {avg_sell:.1f}, E: {avg_exit:.1f}, W: {total_weight:.1f}"
        }
