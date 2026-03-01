import asyncio
import sys
import os
from typing import Dict, Any

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

from src.court2.council import CouncilSession
from src.court2.types import JudgeVote, MarketVector, Mode
from src.court2.judges.base import Judge

class MockJudge(Judge):
    def __init__(self, id: str, weight: float, decision: str, confidence: float = 0.8, sleep: float = 0.1):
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

async def run_forensic(context: Dict[str, Any]) -> Dict[str, Any]:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    sys.path.append(project_root)

    mode = context.get('mode', 'FULL_RECONSTRUCTION')

    if mode == 'NORMAL_CONSENSUS':
        judges = [
            MockJudge("Judge_Trend", 5.0, "BUY"),
            MockJudge("Judge_MarketMaker", 4.0, "BUY"),
            MockJudge("J3", 1.0, "SELL")
        ]
        council = CouncilSession(judges)
        market = MarketVector(0, 0, 0, 0, 0)
        verdict, _ = await council.run(market, {j.id for j in judges}, {})
        return {
            'decision': verdict.decision,
            'confidence': verdict.confidence,
            'mode': verdict.mode
        }
    elif mode == 'ELITE_CONFLICT':
        judges = [
            MockJudge("Judge_Trend", 5.0, "BUY"),
            MockJudge("Judge_MarketMaker", 5.0, "SELL")
        ]
        for i in range(8):
            judges.append(MockJudge(f"Dummy_{i}", 0.1, "BUY"))
        council = CouncilSession(judges)
        market = MarketVector(0, 0, 0, 0, 0)
        verdict, _ = await council.run(market, {j.id for j in judges}, {})
        return {
            'decision': verdict.decision,
            'strong_conflict': verdict.strong_conflict
        }
    elif mode == 'LATENCY_TIMEOUT':
        judges = [
            MockJudge("J1_Slow", 3.0, "BUY", sleep=1.5)
        ]
        council = CouncilSession(judges)
        market = MarketVector(0, 0, 0, 0, 0)
        verdict, _ = await council.run(market, {j.id for j in judges}, {})
        return {
            'decision': verdict.decision,
            'mode': verdict.mode
        }
    elif mode == 'DEGRADED_MODE':
        judges = [
            MockJudge("Judge_Trend", 3.0, "BUY")
        ]
        council = CouncilSession(judges)
        market = MarketVector(0, 0, 0, 0, 0)
        verdict, _ = await council.run(market, {j.id for j in judges}, {})
        return {
            'mode': verdict.mode,
            'confidence': verdict.confidence
        }
    else:
        # Default to FULL_RECONSTRUCTION if mode is not specified or unknown
        judges = [
            MockJudge("Judge_Trend", 5.0, "BUY"),
            MockJudge("Judge_MarketMaker", 4.0, "BUY"),
            MockJudge("J3", 1.0, "SELL")
        ]
        council = CouncilSession(judges)
        market = MarketVector(0, 0, 0, 0, 0)
        verdict, _ = await council.run(market, {j.id for j in judges}, {})
        return {
            'decision': verdict.decision,
            'confidence': verdict.confidence,
            'mode': verdict.mode
        }

if __name__ == "__main__":
    context = {}
    result = asyncio.run(run_forensic(context))
    print(result)