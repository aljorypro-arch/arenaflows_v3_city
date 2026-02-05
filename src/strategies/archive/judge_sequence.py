from typing import Optional, List
import pandas as pd
from .fact_protocol import BaseJudge, Fact

class JudgeSequence(BaseJudge):
    """
    قاضي التتابع البنيوي (The Structurer).
    يعتمد فقط على Facts من نوع SWING لتحديد HH/HL/LH/LL.
    """

    def __init__(self, name: str = "JudgeSequence", bus: any = None):
        super().__init__(name, bus)
        self.last_high = None  # (price, index/timestamp)
        self.last_low = None   # (price, index/timestamp)

    def evaluate(self, data: pd.DataFrame, facts: List[Fact] = []) -> Optional[Fact]:
        if not facts:
            return None

        # We look at the latest fact. If it's a SWING, we process it.
        # This assumes the ContextAssembler calls us immediately after a Swing is detected.
        last_fact = facts[-1]
        
        if last_fact.type != "SWING":
            return None

        swing_type = last_fact.payload["swing_type"]
        price = last_fact.payload["price"]
        index = last_fact.payload["index"] # timestamp usually

        # --- HIGH sequence ---
        if swing_type == "HIGH":
            if self.last_high is None:
                self.last_high = (price, index)
                # First point, no sequence yet
                return None

            prev_price, _ = self.last_high
            label = "HH" if price > prev_price else "LH"

            self.last_high = (price, index)

            return Fact(
                type="SEQUENCE",
                payload={
                    "from": "HIGH",
                    "label": label,
                    "current_price": price,
                    "previous_price": prev_price,
                    "index": index
                },
                confidence=0.85,
                timestamp=int(index) if isinstance(index, (int, float)) else 0
            )

        # --- LOW sequence ---
        if swing_type == "LOW":
            if self.last_low is None:
                self.last_low = (price, index)
                # First point, no sequence yet
                return None

            prev_price, _ = self.last_low
            label = "HL" if price > prev_price else "LL"

            self.last_low = (price, index)

            return Fact(
                type="SEQUENCE",
                payload={
                    "from": "LOW",
                    "label": label,
                    "current_price": price,
                    "previous_price": prev_price,
                    "index": index
                },
                confidence=0.85,
                timestamp=int(index) if isinstance(index, (int, float)) else 0
            )

        return None
