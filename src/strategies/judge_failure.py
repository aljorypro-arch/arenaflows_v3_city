from typing import Optional, List
import pandas as pd
from .fact_protocol import BaseJudge, Fact

class JudgeFailure(BaseJudge):
    """
    قاضي فشل الكسر (Trap Detector).
    يراقب ما بعد الكسر لفترة محددة.
    """

    def __init__(self, name: str = "JudgeFailure", bus: any = None, max_bars_after: int = 3):
        super().__init__(name, bus)
        self.max_bars_after = max_bars_after
        self.active_break = None  # dict يحمل حالة الكسر

    def evaluate(self, data: pd.DataFrame, facts: List[Fact] = []) -> Optional[Fact]:
        idx = int(data["timestamp"].iloc[-1]) if "timestamp" in data.columns else int(data.index[-1])
        close = float(data["close"].iloc[-1])

        # Capture New Break
        # We assume strict chronological order. If a new BREAK fact arrives, we start monitoring.
        # Check last few facts for a fresh BREAK
        for f in reversed(facts):
             if f.type == "BREAK":
                 # Check if this is a NEW break we haven't tracked yet or are currently tracking
                 if self.active_break is None or self.active_break['start_index'] != f.payload['index']:
                     self.active_break = {
                        "direction": f.payload["direction"],
                        "level": f.payload["level"],
                        "start_index": f.payload["index"]
                    }
                 break

        if not self.active_break:
            return None

        # Check if we are still within the monitoring window relative to the break index
        # This implies we can calculate "bars since break".
        # Since we don't have bar count easily from timestamp diffs without knowing TF,
        # we might need to rely on index counts if data index is sequential.
        # Limitation: If index is timestamp, this logical check 'idx - start_index' is huge number.
        # We need a better way to count bars.
        
        # Assumption: 'evaluate' is called on each new bar. We can just track internal counter?
        # But 'BaseJudge' is stateless between calls unless we store state in self.
        # 'self.active_break' is state.
        
        # BUT: 'start_index' from Fact might be a timestamp.
        # If 'idx' is also a timestamp, subtraction gives time delta.
        # If TF is 5m (300s), 3 bars = 900s.
        
        # NOTE: To be robust, let's assume 'index' in payload IS the timestamp as per JudgeSwing implementation.
        # We'll use a rough time estimate or simple call counting if we knew the flow.
        # Creating a robust "bars passed" check without explicit logic is hard with just timestamps.
        # I will implement a counter in `active_break` incremented on each evaluate call.
        
        if "bars_passed" not in self.active_break:
            self.active_break["bars_passed"] = 0
            
        self.active_break["bars_passed"] += 1
        bars_passed = self.active_break["bars_passed"]

        if bars_passed > self.max_bars_after:
            self.active_break = None
            return None

        direction = self.active_break["direction"]
        level = self.active_break["level"]

        # Check Failure
        failed = False
        if direction == "UP":
            if close < level:
                failed = True
        else: # DOWN
            if close > level:
                failed = True

        if failed:
            res = Fact(
                type="FAILURE",
                payload={
                    "direction": direction,
                    "level": float(level),
                    "failed": True,
                    "bars_after": bars_passed,
                    "index": idx
                },
                confidence=0.95,
                timestamp=idx
            )
            # Reset after detecting failure
            self.active_break = None
            return res

        return None
