import pytest
import asyncio
import time
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.court.council import CouncilSession, Verdict
from datetime import datetime
from datetime import datetime

class MockJudge:
    def __init__(self, name, sleep_time, verdict="WAIT"):
        self.name = name
        self.sleep_time = sleep_time
        self.verdict = verdict

    async def get_verdict(self, symbol, my_pos=None):
        await asyncio.sleep(self.sleep_time)
        return {
            "direction": self.verdict,
            "confidence": 90.0,
            "comment": f"Slept for {self.sleep_time}s",
            "verdict_id": "test-id",
            "timestamp": datetime.now().isoformat()
        }

@pytest.mark.asyncio
async def test_council_parallel_execution():
    # Setup 3 judges with different sleep times
    # Sum of sleeps = 0.5 + 0.5 + 0.5 = 1.5s
    # Max sleep = 0.5s
    # If parallel, total time should be around 0.5s (+ overhead), definitely < 1.0s
    judges = [
        MockJudge("FastJudge", 0.1, "BUY"),
        MockJudge("SlowJudge1", 0.5, "SELL"),
        MockJudge("SlowJudge2", 0.5, "WAIT")
    ]
    
    council = CouncilSession(judges, None, None, None, None)
    
    start_time = time.time()
    await council.convene()
    end_time = time.time()
    
    duration = end_time - start_time
    print(f"\nTest Duration: {duration:.4f}s")
    
    # Assert successful parallel execution
    assert duration < 1.0, f"Execution took {duration}s, expected < 1.0s (Parallel check)"
    assert duration >= 0.5, "Execution was impossibly fast!"

    # Check metrics
    assert len(council.last_votes) == 3
    for vote in council.last_votes:
        assert vote.execution_time > 0
        print(f"Judge {vote.judge_name} took {vote.execution_time:.4f}s")
        if vote.judge_name == "FastJudge":
            assert vote.execution_time >= 0.1
        if vote.judge_name.startswith("SlowJudge"):
            assert vote.execution_time >= 0.5

if __name__ == "__main__":
    asyncio.run(test_council_parallel_execution())
