"""
🏛️ التحقق من مجلس الحكم V2 (Court V2 Verification)
-------------------------------------------------
يختبر هذا الملف منطق 'مجلس الحكم' (Council Session) المطور، بما في ذلك 
إجماع القضاة، حالات التعارض (Conflict)، النمط المتدهور (Degraded Mode)، وأوقات الاستجابة.
"""
import asyncio
import sys
import os
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.court2.council import CouncilSession
from src.court2.types import JudgeVote, MarketVector, Mode
from src.court2.judges.base import Judge

# --- Mock Judges ---
class MockJudge(Judge):
    """
    قاضي وهمي مطور (Mock Judge) لاختبار منطق التصويت.
    
    يمتلك وزناً (Weight) وقراراً مسبقاً، ويحاكي زمن استجابة (Latency) 
    لاختبار قدرة المجلس على التعامل مع التأخير.
    """
    def __init__(self, id, weight, decision, confidence=0.8, sleep=0.1):
        self.id = id
        self.weight = weight
        self.decision = decision
        self.confidence = confidence
        self.sleep = sleep

    async def vote(self, market: MarketVector) -> JudgeVote:
        await asyncio.sleep(self.sleep)
        return JudgeVote(
            judge_id=self.id,
            decision=self.decision,
            confidence=self.confidence,
            weight=self.weight
        )

# --- Test Cases ---

    # ... (Keep previous tests) ...

async def test_elite_conflict() -> None:
    """
    اختبار حالة 'التعارض النخبوي' (Elite Conflict).
    
    يتحقق من قدرة النظام على تجميد القرار (VETO) عندما يختلف اثنان من 
    القضاة الكبار (ذوي الأوزان العالية) في حكمهم.
    """
    print("\n--- Test 2: Elite Conflict (Veto) ---")
    # Need enough judges so 20% >= 2. (Minimum 10 judges)
    # J1, J2 are heavy (5.0). Others are light (0.1).
    judges = [
        MockJudge("Judge_Trend", 5.0, "BUY"),
        MockJudge("Judge_MarketMaker", 5.0, "SELL"), # Conflict!
    ]
    # Add 8 dummies
    for i in range(8):
        judges.append(MockJudge(f"Dummy_{i}", 0.1, "BUY"))
        
    council = CouncilSession(judges)
    market = MarketVector(0,0,0,0,0)
    
    verdict, _ = await council.run(market, {j.id for j in judges}, {})
    print(f"Verdict: {verdict.decision} (Conf: {verdict.confidence:.2f})")
    print(f"Strong Conflict: {verdict.strong_conflict}")
    
    assert verdict.decision == "WAIT"
    assert verdict.strong_conflict

async def test_normal_consensus() -> None:
    """
    اختبار 'الإجماع الطبيعي' (Normal Consensus).
    
    يتحقق من أن المجلس يصدر قراراً صحيحاً (BUY/SELL) عندما تتوافق أغلبية 
    الأوزان المطلوبة على اتجاه معين.
    """
    print("\n--- Test 1: Normal Consensus (BUY) ---")
    judges = [
        MockJudge("Judge_Trend", 5.0, "BUY"),       # Counts as Elite & Required
        MockJudge("Judge_MarketMaker", 4.0, "BUY"), # Counts as Required
        MockJudge("J3", 1.0, "SELL")
    ]
    council = CouncilSession(judges)
    market = MarketVector(0,0,0,0,0)
    
    verdict, _ = await council.run(market, {j.id for j in judges}, {})
    print(f"Verdict: {verdict.decision} (Conf: {verdict.confidence:.2f})")
    print(f"Strong Conflict: {verdict.strong_conflict}")
    print(f"Mode: {verdict.mode}")

    # Debug CR calculation manually if failed
    # Total Weight = 10.
    # BUY score = 5*0.8 + 4*0.8 = 7.2
    # SELL score = 1*0.8 = 0.8
    # CR = 7.2 / 8.0 = 0.9.
    
    if verdict.decision != "BUY":
        print("!!! Consensus Failed !!!")
    
    assert verdict.decision == "BUY"
    assert verdict.confidence > 0.8 # Should be around 0.9

async def test_latency_timeout() -> None:
    """
    اختبار 'تجاوز زمن الاستجابة' (Latency Timeout).
    
    يتحقق من أن النظام يحكم بـ 'الانتظار' (WAIT) إذا تأخر القضاة الأساسيون 
    عن تقديم شهاداتهم ضمن الوقت المسموح به.
    """
    print("\n--- Test 3: Latency Timeout (Risk Discount) ---")
    # ROUND1_TIMEOUT_SEC is 1.0s in config
    judges = [
        MockJudge("J1_Slow", 3.0, "BUY", sleep=1.5) # Sleeping > 1.0s
    ]
    council = CouncilSession(judges)
    market = MarketVector(0,0,0,0,0)
    
    verdict, _ = await council.run(market, {j.id for j in judges}, {})
    print(f"Verdict: {verdict.decision}")
    print(f"Mode: {verdict.mode}")
    
    # New logic: Fail-Fast returns WAIT on timeout
    assert verdict.decision == "WAIT"

async def test_degraded_mode() -> None:
    """
    اختبار 'النمط المتدهور' (Degraded Mode).
    
    يتحقق من وضع النظام عندما يغيب أحد القضاة الأساسيين (Required Judges)، 
    مما يقلل من ثقة المجلس في الحكم النهائي.
    """
    print("\n--- Test 4: Degraded Mode (Missing Judge) ---")
    # REQUIRED: Judge_Trend, Judge_MarketMaker
    judges = [
        MockJudge("Judge_Trend", 3.0, "BUY")
        # Missing MarketMaker
    ]
    council = CouncilSession(judges)
    market = MarketVector(0,0,0,0,0)
    
    verdict, _ = await council.run(market, {j.id for j in judges}, {})
    print(f"Mode: {verdict.mode}")
    print(f"Confidence: {verdict.confidence}")
    
    assert verdict.mode == "DEGRADED"

if __name__ == "__main__":
    asyncio.run(test_normal_consensus())
    asyncio.run(test_elite_conflict())
    asyncio.run(test_latency_timeout())
    asyncio.run(test_degraded_mode())
    print("\n✅ All Court V2 Tests Passed!")
