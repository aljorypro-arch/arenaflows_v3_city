from typing import List, Dict, Any
import pandas as pd
from src.core.agent import BaseAgent
from .fact_protocol import Fact
from .judge_swing import JudgeSwing
from .judge_sequence import JudgeSequence
from .judge_break import JudgeBreak
from .judge_failure import JudgeFailure
from .judge_impulse import JudgeImpulse
from .judge_zone_retest import JudgeZoneRetest # New Gatekeeper
import json

class ContextAssembler(BaseAgent):
    """
    مجمّع السياق (Court Clerk).
    يدير الجلسة، يستدعي القضاة، ويجمع ملف القضية النهائي.
    """
    
    def __init__(self, name: str = "ContextAssembler", bus: any = None):
        super().__init__(name, bus)
        
        # 🏛️ The Panel of Judges (Strict Order)
        self.judges = [
            JudgeSwing(),      # 1. Base Facts (Highs/Lows)
            JudgeSequence(),   # 2. Structure (HH/HL...)
            JudgeBreak(),      # 3. Events (BOS/CHOCH)
            JudgeFailure(),    # 4. Traps (Fakeouts)
            JudgeImpulse(),    # 5. Momentum
            JudgeZoneRetest()  # 6. The Gatekeeper (Filters noise)
        ]
        
        self.facts_history: List[Fact] = []
        self.current_case_id: str = "CASE_INIT"

    async def setup(self):
        pass

    def process_candle(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Main pipeline execution per candle.
        Returns a 'CaseFile' dictionary.
        """
        
        # 1. Run Judges strictly in order
        # Each judge sees the DataFrame and the ACCUMULATED facts
        
        new_facts_this_round = []
        
        for judge in self.judges:
            # We pass the FULL history + new facts found in this very round valid so far
            # Actually, standard is to pass full history.
            current_context = self.facts_history + new_facts_this_round
            
            fact = judge.evaluate(df, current_context)
            
            if fact:
                new_facts_this_round.append(fact)
        
        # 2. Update History
        self.facts_history.extend(new_facts_this_round)
        
        # 3. Assemble Case File (Snapshot)
        # We only emit a case file if something interesting happened (new facts),
        # OR we can emit a heartbeat.
        # For efficiency, let's always return the current state summary.
        
        case_file = {
            "case_id": f"CASE_{len(self.facts_history)}",
            "timestamp": int(df.iloc[-1]['time']) if 'time' in df.columns else 0,
            "latest_facts": [self._fact_to_dict(f) for f in new_facts_this_round],
            "structural_summary": self._summarize_structure(),
            "active_flags": self._active_flags()
        }
        
        return case_file

    def _fact_to_dict(self, fact: Fact) -> dict:
        return {
            "type": fact.type,
            "payload": fact.payload,
            "confidence": fact.confidence,
            "timestamp": fact.timestamp
        }

    def _summarize_structure(self) -> dict:
        # Quick helper to extract latest structure from sequence sequence
        seq_facts = [f for f in self.facts_history if f.type == "SEQUENCE"]
        if not seq_facts:
            return {"status": "NO_STRUCTURE"}
            
        return {"last_sequence": seq_facts[-1].payload}

    def _active_flags(self) -> List[str]:
        # Check if we have an active break failure?
        flags = []
        # Simple scan
        if any(f.type == "FAILURE" for f in self.facts_history[-5:]):
            flags.append("RECENT_FAILURE")
        return flags
