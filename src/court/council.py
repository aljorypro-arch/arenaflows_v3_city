import logging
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

class CouncilSession:
    """
    مجلس الحكمة (The Council of Wisdom).
    ينعقد دورياً لوزن آراء القضاة وإصدار المراسيم السيادية.
    """
    def __init__(self, judges: List[Any], execution_engine: Any, karma_ledger: Any, recorder: Any = None):
        self.judges = judges
        self.execution = execution_engine
        self.karma = karma_ledger
        self.recorder = recorder

    async def convene(self, prices: Dict[str, float] = None, position: Dict[str, Any] = None):
        """
        🔨 عقد الجلسة (The Gavel Bangs).
        1. جمع الأصوات (Collect Votes).
        2. حساب الإجماع (Consensus Calculation).
        3. إصدار المرسوم (Issue Mandate).
        """
        timestamp = datetime.now()
        session_id = timestamp.strftime("CASE-%Y%m%d-%H%M")
        
        logger.console(f"⚖️ Council Session Started (Case: {session_id})")
        
        votes = []
        
        # 1. جمع الشهادات من القضاة
        for judge in self.judges:
            try:
                # تمرير الوعي بالمركز للقاضي
                verdict_data = await judge.get_verdict("BTCUSDT", my_pos=position) 
                
                vote = Verdict(
                    direction=verdict_data.get('direction', 'WAIT').upper(),
                    confidence=float(verdict_data.get('confidence', 0.0)),
                    comment=verdict_data.get('comment', ''),
                    judge_name=judge.name
                )
                
                votes.append(vote)
                logger.info(f"🗳️ القاضي {judge.name}: {vote.direction} (ثقة {vote.confidence}%) - {vote.comment}")
                
                # تسجيل الصوت في سجل الكارما للمحاسبة لاحقاً
                if self.karma:
                    current_price = 0.0
                    if prices and "BTCUSDT" in prices:
                         current_price = prices["BTCUSDT"]
                    await self.karma.record_vote(judge.name, "BTCUSDT", vote, current_price)
                
            except Exception as e:
                logger.error(f"⚠️ فشل القاضي {judge.name} في التصويت: {e}")

        # 2. حساب الإجماع الموزون
        final_decision = await self._calculate_consensus(votes)
        
        # 3. التنفيذ
        if final_decision['action'] in ['BUY', 'SELL']:
            logger.console(f"📜 SOVEREIGN DECREE: {final_decision['action']} | Size: {final_decision['size']}% | Score: {final_decision['score']:.1f}")
            logger.info(f"   التفاصيل: {final_decision['details']}")
            
            if self.execution:
                await self.execution.execute_mandate(final_decision)
        else:
            logger.console("🧘 Council Decision: WAIT (Quorum not reached)")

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
        total_weight = 0.0
        
        for vote in votes:
            # الحصول على وزن القاضي من سجل الكارما
            weight = 1.0
            if self.karma:
                weight = await self.karma.get_judge_weight(vote.judge_name)
            
            # القوة = الثقة * وزن القاضي
            power = vote.confidence * weight
            
            # Mapping Futures terms to Council terms
            direction = vote.direction.upper()
            if direction == 'LONG': direction = 'BUY'
            if direction == 'SHORT': direction = 'SELL'
            
            if direction == 'BUY':
                total_score_buy += power
            elif direction == 'SELL':
                total_score_sell += power
                
            # نجمع الوزن فقط إذا كان القاضي قد شارك برأي (Buy/Sell/Wait)
            # لكن Wait لا تضيف لـ score_x ولكن تضيف للوزن الكلي (تخفف حدة القرار)
            total_weight += weight
            
        if total_weight == 0:
            return {'action': 'WAIT', 'size': 0, 'score': 0, 'details': 'No valid votes'}

        # التطبيع (Normalization)
        avg_buy = total_score_buy / total_weight
        avg_sell = total_score_sell / total_weight
        
        # النتيجة الصافية (Net Score)
        # إذا كان avg_buy 60 و avg_sell 10 -> الصافي 50 لصالح الشراء
        net_score = avg_buy - avg_sell 
        
        action = 'WAIT'
        size = 0.0
        final_score = abs(net_score)
        
        # عتبة التنفيذ السيادية (50%)
        if final_score >= 50.0:
            if net_score > 0:
                action = 'BUY'
            else:
                action = 'SELL'
            
            # قانون التخصيص الحكيم:
            # قوة 50 = 50% من المحفظة
            # قوة 100 = 100% من المحفظة
            size = final_score
            
        return {
            'action': action,
            'size': size,
            'score': final_score,
            'details': f"Buy Power: {avg_buy:.1f}, Sell Power: {avg_sell:.1f}, Total Weight: {total_weight:.1f}"
        }
